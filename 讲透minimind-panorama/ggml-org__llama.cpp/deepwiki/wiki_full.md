# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ecrc](.ecrc)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [app/CMakeLists.txt](app/CMakeLists.txt)
- [app/llama.cpp](app/llama.cpp)
- [common/CMakeLists.txt](common/CMakeLists.txt)
- [common/arg.cpp](common/arg.cpp)
- [common/build-info.cpp.in](common/build-info.cpp.in)
- [common/build-info.h](common/build-info.h)
- [common/common.cpp](common/common.cpp)
- [common/common.h](common/common.h)
- [common/http.h](common/http.h)
- [docs/build.md](docs/build.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/test-cmake/.gitignore](examples/test-cmake/.gitignore)
- [examples/test-cmake/CMakeLists.txt](examples/test-cmake/CMakeLists.txt)
- [examples/test-cmake/README.md](examples/test-cmake/README.md)
- [examples/test-cmake/build.sh](examples/test-cmake/build.sh)
- [examples/test-cmake/test-cmake.cpp](examples/test-cmake/test-cmake.cpp)
- [ggml/CMakeLists.txt](ggml/CMakeLists.txt)
- [ggml/src/CMakeLists.txt](ggml/src/CMakeLists.txt)
- [ggml/src/ggml-backend-reg.cpp](ggml/src/ggml-backend-reg.cpp)
- [ggml/src/ggml-cuda/CMakeLists.txt](ggml/src/ggml-cuda/CMakeLists.txt)
- [ggml/src/ggml-hip/CMakeLists.txt](ggml/src/ggml-hip/CMakeLists.txt)
- [ggml/src/ggml-musa/CMakeLists.txt](ggml/src/ggml-musa/CMakeLists.txt)
- [include/llama.h](include/llama.h)
- [src/llama.cpp](src/llama.cpp)
- [tools/cli/README.md](tools/cli/README.md)
- [tools/cli/cli.cpp](tools/cli/cli.cpp)
- [tools/completion/README.md](tools/completion/README.md)
- [tools/server/CMakeLists.txt](tools/server/CMakeLists.txt)
- [tools/server/README.md](tools/server/README.md)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-context.h](tools/server/server-context.h)
- [tools/server/server-cors-proxy.h](tools/server/server-cors-proxy.h)
- [tools/server/server-http.cpp](tools/server/server-http.cpp)
- [tools/server/server-http.h](tools/server/server-http.h)
- [tools/server/server-models.cpp](tools/server/server-models.cpp)
- [tools/server/server-models.h](tools/server/server-models.h)
- [tools/server/server-task.cpp](tools/server/server-task.cpp)
- [tools/server/server-task.h](tools/server/server-task.h)
- [tools/server/server.cpp](tools/server/server.cpp)
- [tools/server/tests/unit/test_proxy.py](tools/server/tests/unit/test_proxy.py)
- [tools/server/tests/unit/test_router.py](tools/server/tests/unit/test_router.py)
- [tools/server/tests/unit/test_security.py](tools/server/tests/unit/test_security.py)
- [tools/server/tests/utils.py](tools/server/tests/utils.py)
- [tools/tuning/CMakeLists.txt](tools/tuning/CMakeLists.txt)

</details>



This document introduces `llama.cpp` as a high-performance C/C++ inference library for large language models (LLMs) and vision-language models (VLMs), summarizing its goals, supported model families, runtime components, and hardware support. It serves as an orientation page; detailed topics are covered in child pages such as [[3. Core Library Architecture]] (for libllama components), [[5. GPU and Accelerator Backends]] (for hardware acceleration), [[6. User Tools and Interfaces]] (for CLI, HTTP server, and web UIs), and [[9. Development and Contributing]] (for build systems and testing). [README.md:1-24](), [README.md:66-88]()

**Scope:** This page describes the project architecture, initialization sequences, device orchestration, and configuration options. It is backed by citations from the core codebase including `include/llama.h`, `src/llama.cpp`, `common/common.h`, and `CMakeLists.txt`. [include/llama.h:1-120](), [src/llama.cpp:1-135](), [common/common.h:1-118](), [CMakeLists.txt:1-140]()

Sources: [README.md:1-24](), [README.md:66-88](), [include/llama.h:1-120](), [src/llama.cpp:1-135](), [common/common.h:1-118](), [CMakeLists.txt:1-140]()

---

## What is llama.cpp?

`llama.cpp` is designed to enable local and cloud LLM/VLM inference with minimal setup and state-of-the-art performance across diverse hardware architectures [README.md:20-23](). Built on top of the `ggml` tensor library, it provides a portable C/C++ implementation that operates without heavy runtime dependencies [README.md:24](), [README.md:7]().

### Purpose and Key Features

The library and its ecosystem provide robust features for high-throughput and resource-constrained environments:

| Feature Area | Implementation / Capability | Code / Documentation Reference |
|---|---|---|
| **Core Inference** | Pure C/C++ implementation of `libllama` for model loading, prompt evaluation, and token generation. | [README.md:7](), [include/llama.h:60-70]() |
| **Tensor Substrate** | Built on `ggml` for tensor operations, computational graph building, and automated memory management. | [README.md:24](), [ggml/CMakeLists.txt:1-50]() |
| **Quantization** | Comprehensive integer and floating-point quantization formats (from 1.5-bit up to 8-bit, FP8/FP4 types) to reduce memory bandwidth bottlenecks. | [include/llama.h:118-162]() |
| **Hardware Offloading** | Native support for CPU SIMD (AVX, AVX2, AVX512, ARM NEON, RVV), GPU accelerators (CUDA, Metal, Vulkan, SYCL, HIP/ROCm), and distributed RPC. | [src/llama.cpp:102-116](), [tools/server/README.md:71-77]() |
| **Continuous Batching** | Multi-slot parallel decoding and request batching managed by `server_batch` and scheduling components. | [tools/server/README.md:12-13](), [tools/server/server-context.cpp:152-184]() |
| **Structured Output** | Grammar-constrained generation using GBNF grammars and JSON schema parsing. | [tools/server/README.md:16](), [common/common.h:193-196]() |

Sources: [README.md:7-24](), [include/llama.h:60-162](), [ggml/CMakeLists.txt:1-50](), [src/llama.cpp:102-116](), [tools/server/README.md:12-16](), [tools/server/server-context.cpp:152-184](), [common/common.h:193-196]()

---

## Design Philosophy

The project adheres to several core design principles:
1. **Zero External Dependencies:** The core library compiles as standard C/C++ without requiring heavy runtime frameworks [README.md:7]().
2. **Dynamic Backend Loading:** Hardware backends (CUDA, Metal, Vulkan, CPU) are dynamically loaded via `ggml_backend_load_all()` during initialization [src/llama.cpp:102-135]().
3. **Memory-Mapped Loading:** Models stored in the `GGUF` format are memory-mapped (`mmap`) by default to enable fast startup and efficient virtual memory utilization [src/llama.cpp:50-64](), [src/llama.cpp:94-96]().
4. **Configurable Execution Contexts:** Parameters like KV cache data types (`-ctk`, `-ctv`), thread counts, and flash attention can be tuned at runtime or via the HTTP server interface [tools/server/README.md:38-72]().

Sources: [README.md:7](), [src/llama.cpp:50-64](), [src/llama.cpp:94-135](), [tools/server/README.md:38-72]()

---

## System Architecture Overview

The following diagram bridges natural language system roles to exact code entities within the `llama.cpp` codebase.

### System-to-Code Mapping: Initialization and Device Allocation

```mermaid
graph TB
    subgraph NaturalLanguageSpace["System Concepts"]
        CLI["CLI Tool / Server Entry"]
        BackendManager["Backend Registry"]
        DeviceAllocator["Device Offloader"]
        TensorSubstrate["GGML Tensor Core"]
    end

    subgraph CodeEntitySpace["Code Entities"]
        MainApp["tools/cli/cli.cpp or tools/server/server.cpp"]
        InitFn["llama_backend_init() (src/llama.cpp)"]
        LoadAll["ggml_backend_load_all() (ggml/src/ggml-backend.cpp)"]
        PrepDevices["llama_prepare_model_devices() (src/llama.cpp)"]
        DevLookup["ggml_backend_dev_by_type()"]
        GGMLInit["ggml_init() (ggml/src/ggml.c)"]
    end

    CLI --> MainApp
    MainApp --> InitFn
    InitFn --> LoadAll
    InitFn --> GGMLInit
    MainApp --> PrepDevices
    PrepDevices --> DevLookup
    BackendManager --> LoadAll
    DeviceAllocator --> PrepDevices
    TensorSubstrate --> GGMLInit

    classDef default stroke:#000,fill:#fff;
```

Sources: [src/llama.cpp:102-185](), [tools/server/server.cpp:1-55](), [ggml/CMakeLists.txt:1-50]()

---

## Major Components

### 1. Core Library (`libllama`)
Defined primarily in `include/llama.h` and implemented across `src/llama.cpp`, `src/llama-context.cpp`, `src/llama-model.cpp`, and `src/llama-vocab.cpp`, `libllama` manages the end-to-end model lifecycle:
- **Model Loading:** Parses `GGUF` headers, metadata key-values, and tensor weights, supporting `mmap` and `mlock` modes [src/llama.cpp:50-76]().
- **Context Management:** Manages the `llama_context` lifecycle, KV cache memory buffers, and token decoding pipelines.
- **Tokenization:** Supports multiple vocabulary tokenization algorithms including Byte-Level BPE (SPM/BPE), WordPiece (WPM), and Unigram (UGM) [include/llama.h:72-82]().

### 2. GGML Tensor Substrate (`ggml`)
Located in the `ggml/` subdirectory, GGML provides the low-level tensor operations, automatic differentiation, graph optimization (`ggml-opt`), and CPU/GPU backend scheduling [ggml/CMakeLists.txt:1-50](). It defines tensor types, quantization routines, and dynamic backend registration (`ggml-backend-reg.cpp`) [src/llama.cpp:102-135]().

### 3. Hardware Acceleration Backends
Backends are modularly structured in `ggml/src/`:
- **CPU Backend:** Optimized SIMD kernels (AVX2, AVX-512, ARM NEON, RISC-V RVV) and KleidiAI integration [CMakeLists.txt:150-180]().
- **CUDA Backend (`ggml-cuda`):** NVIDIA GPU acceleration featuring Flash Attention, custom quantization multiplication kernels (`mmq`/`mmv`), and CUDA graphs.
- **Metal Backend (`ggml-metal`):** Apple Silicon support via Metal Shading Language (MSL) pipelines.
- **Vulkan & SYCL:** Cross-platform GPU runtimes via SPIR-V and oneAPI.

### 4. User Tools and Interfaces
- **CLI (`tools/cli/`):** Interactive terminal inference and VLM sessions [README.md:56,70]().
- **HTTP Server (`tools/server/`):** OpenAI and Anthropic compatible REST API server supporting parallel slot scheduling, continuous batching, tool use/function calling, and an embedded SvelteKit Web UI [README.md:60](), [tools/server/README.md:1-21]().

Sources: [include/llama.h:60-82](), [src/llama.cpp:50-135](), [tools/server/README.md:1-21](), [ggml/CMakeLists.txt:1-50]()

---

## Inference Data Flow

The following sequence diagram illustrates the control flow from application startup, through backend initialization, to device preparation.

### Sequence: Backend Initialization and Device Binding

```mermaid
sequenceDiagram
    participant User as "Application / CLI"
    participant LlamaCpp as "llama_backend_init (src/llama.cpp)"
    participant GGMLReg as "ggml_backend_load_all (ggml/src/ggml-backend.cpp)"
    participant ModelPrep as "llama_prepare_model_devices (src/llama.cpp)"
    participant DeviceDev as "ggml_backend_dev_by_type (ggml/src/ggml-backend.cpp)"

    User->>LlamaCpp: "llama_backend_init()"
    LlamaCpp->>GGMLReg: "Check ggml_backend_reg_count()"
    alt "Registry empty"
        GGMLReg->>GGMLReg: "Load dynamic backend plugins"
    end
    User->>ModelPrep: "llama_prepare_model_devices(params, model)"
    alt "Default device selection"
        ModelPrep->>DeviceDev: "Query GPU/IGPU/CPU devices"
        DeviceDev-->>ModelPrep: "Return active backend device list"
    end
```

Sources: [src/llama.cpp:102-185]()

---

## Build System & Tooling

The build system is orchestrated via CMake (`CMakeLists.txt` and `ggml/CMakeLists.txt`), supporting cross-compilation, sanitizers (Address, Thread, Undefined), and optional components [CMakeLists.txt:1-150](), [ggml/CMakeLists.txt:1-140]().

Key CMake configuration options include:
- `BUILD_SHARED_LIBS`: Build shared libraries (`ON` by default on most platforms) [CMakeLists.txt:75-79]().
- `LLAMA_BUILD_SERVER`: Build the high-performance `llama-server` binary [CMakeLists.txt:135]().
- `LLAMA_BUILD_EXAMPLES` / `LLAMA_BUILD_TOOLS`: Build command-line examples and diagnostic tools [CMakeLists.txt:133-134]().
- Hardware flags such as `GGML_CUDA`, `GGML_METAL`, `GGML_VULKAN`, and `GGML_SYCL` to activate specific accelerator backends.

Sources: [CMakeLists.txt:1-150](), [ggml/CMakeLists.txt:1-140]()

---

## Related Child Pages

- [[2. Getting Started]] — Installation, building across platforms, and running your first inference.
- [[3. Core Library Architecture]] — Detailed breakdown of `libllama`, model loading, tokenization, and KV cache management.
- [[4. GGML Tensor Library]] — Tensor structures, computational graphs, and quantization formats.
- [[5. GPU and Accelerator Backends]] — Deep dive into CUDA, Metal, Vulkan, SYCL, and other hardware backends.
- [[6. User Tools and Interfaces]] — Guide to `llama-cli`, `llama-server`, HTTP REST endpoints, and the Web UI.
- [[7. Model Pipeline]] — GGUF file format, HuggingFace conversion scripts, and quantization tools.
- [[8. Advanced Features]] — GBNF grammars, Flash Attention, speculative decoding, and distributed inference.
- [[9. Development and Contributing]] — Build configuration, testing infrastructure, CI/CD pipelines, and contribution guidelines.
- [[10. Glossary]] — Definitions of domain-specific terminology, acronyms, and code pointers.

Sources: [README.md:66-88](), [CMakeLists.txt:1-150]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [common/CMakeLists.txt](common/CMakeLists.txt)
- [docs/build.md](docs/build.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [ggml/CMakeLists.txt](ggml/CMakeLists.txt)
- [ggml/src/CMakeLists.txt](ggml/src/CMakeLists.txt)
- [ggml/src/ggml-backend-reg.cpp](ggml/src/ggml-backend-reg.cpp)
- [ggml/src/ggml-cuda/CMakeLists.txt](ggml/src/ggml-cuda/CMakeLists.txt)
- [ggml/src/ggml-hip/CMakeLists.txt](ggml/src/ggml-hip/CMakeLists.txt)
- [ggml/src/ggml-musa/CMakeLists.txt](ggml/src/ggml-musa/CMakeLists.txt)
- [tools/server/CMakeLists.txt](tools/server/CMakeLists.txt)

</details>



This page serves as the entry point for new users of `llama.cpp`, providing a high-level introduction to installing and building the library, running your first inference, and configuring execution parameters [README.md:20-23](). It orients users to the ecosystem without exposing deep internal implementation details, linking directly to comprehensive child pages for each sub-topic.

For detailed build instructions across platforms and hardware backends, see [Installation and Building](#2.1). For command-line usage, HTTP servers, and examples, see [Basic Usage and Examples](#2.2). For tuning parameters, environment variables, and presets, see [Configuration and Parameters](#2.3).

Sources: [README.md:20-23]()

---

## What llama.cpp Provides

`llama.cpp` is a high-performance C/C++ library designed for efficient inference of large language models (LLMs) and vision-language models (VLMs) with minimal dependencies across diverse local and cloud hardware [README.md:20-24](). 

Key system capabilities include:
- **CPU Optimizations**: SIMD acceleration supporting AVX, AVX2, AVX512, and AMX on x86 architectures, ARM NEON on Apple Silicon, and vector extensions (RVV) on RISC-V [ggml/CMakeLists.txt:141-182]().
- **Hardware Acceleration Backends**: Native support for CUDA, Metal, Vulkan, HIP, SYCL, and other specialized accelerators via `ggml-backend` [ggml/src/ggml-backend-reg.cpp:115-174]().
- **Quantization Formats**: Integer quantization ranging from low-bit to 8-bit to drastically reduce memory usage and accelerate token throughput [docs/build.md:96-145]().
- **Hybrid Execution**: CPU+GPU split execution allowing models exceeding total VRAM capacity to run locally [docs/build.md:33-95]().
- **HTTP API Server**: An OpenAI-compatible REST server featuring streaming, batching, and an embedded Web UI [tools/server/CMakeLists.txt:43-78]().

Sources: [README.md:20-24](), [ggml/CMakeLists.txt:141-182](), [ggml/src/ggml-backend-reg.cpp:115-174](), [docs/build.md:33-95](), [tools/server/CMakeLists.txt:43-78]()

---

## System Overview: Connecting Natural Language Concepts to Code Entities

The following diagram illustrates how user-facing interfaces and binaries map directly to core codebase components and execution targets within `llama.cpp`:

```mermaid
---
title: "System Overview: Connecting Natural Language Concepts to Code Entities"
---
flowchart TD
    UserClient[""User/Client""]
    CliTool[""llama-cli (tools/cli/cli.cpp)""]
    ServerTool[""llama-server (tools/server/server.cpp)""]
    LibLlama[""libllama (src/llama.cpp)""]
    BackendReg[""Backend Registry (ggml/src/ggml-backend-reg.cpp)""]
    GgmlCore[""GGML Tensor Core (ggml/src/)""]
    GgufLoader[""GGUF Model Loader (gguf files)""]

    UserClient -->|""Command Line""| CliTool
    UserClient -->|""HTTP API / Web UI""| ServerTool
    CliTool -->|""Calls API""| LibLlama
    ServerTool -->|""Calls API""| LibLlama
    LibLlama -->|""Parses Model""| GgufLoader
    LibLlama -->|""Dispatches Ops""| BackendReg
    BackendReg -->|""Initializes Devices""| GgmlCore
    GgmlCore -->|""Executes Graph""| BackendReg
```

Sources: [README.md:20-51](), [ggml/src/ggml-backend-reg.cpp:115-174](), [tools/server/CMakeLists.txt:70-78]()

---

## Installation and Building

Building `llama.cpp` from source is managed via **CMake**, targeting standard release configurations and generating binaries in `build/bin` [CMakeLists.txt:1-49](), [docs/build.md:33-41](). A standard CPU build can be executed with:

```bash
cmake -B build
cmake --build build --config Release
```

For advanced configurations—such as enabling GPU backends (CUDA, Metal, Vulkan), cross-compiling using toolchain files in `cmake/`, or utilizing pre-built packages and the Nix flake—see [Installation and Building](#2.1).

Sources: [CMakeLists.txt:1-49](), [docs/build.md:33-41]()

---

## Basic Usage and Examples

Once built or installed, users can interact with models using various command-line tools and servers [README.md:43-51](). For example, downloading and running a model directly from Hugging Face can be accomplished via:

```bash
# Run interactive CLI session
llama-cli -hf ggml-org/Qwen3.5-0.8B-GGUF

# Launch OpenAI-compatible HTTP server
llama-server -hf ggml-org/Qwen3.5-0.8B-GGUF
```

The codebase contains numerous examples ranging from simple CMake targets to diffusion command-line utilities [examples/CMakeLists.txt:1-44](). For detailed instructions on running these tools, see [Basic Usage and Examples](#2.2).

Sources: [README.md:43-51](), [examples/CMakeLists.txt:1-44]()

---

## Request Lifecycle and Inference Flow

```mermaid
---
title: "Request Lifecycle and Inference Flow"
---
sequenceDiagram
    participant UserClient as ""User / HTTP Client""
    participant ToolExec as ""llama-cli / llama-server""
    participant LlamaContext as ""llama_context""
    participant LlamaBatch as ""llama_batch""
    participant GgmlBackend as ""ggml_backend_t""

    UserClient->>ToolExec: ""Send prompt or HTTP request""
    ToolExec->>LlamaContext: ""Tokenize input text (llama_tokenize)""
    ToolExec->>LlamaBatch: ""Assemble token batches (llama_batch)""
    ToolExec->>LlamaContext: ""Execute inference (llama_decode)""
    LlamaContext->>GgmlBackend: ""Compute tensor graph (ggml_graph_compute)""
    GgmlBackend-->>LlamaContext: ""Return logits and states""
    LlamaContext-->>ToolExec: ""Sample next token (llama_sampler_sample)""
    ToolExec-->>UserClient: ""Stream or return generated text""
```

Sources: [tools/server/CMakeLists.txt:5-32](), [common/CMakeLists.txt:54-132]()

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

Sources: [README.md:66-88]()

---

# Page: Installation and Building

# Installation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devops/nix/devshells.nix](.devops/nix/devshells.nix)
- [.devops/nix/nixpkgs-instances.nix](.devops/nix/nixpkgs-instances.nix)
- [.devops/nix/package-gguf-py.nix](.devops/nix/package-gguf-py.nix)
- [.devops/nix/package.nix](.devops/nix/package.nix)
- [.devops/nix/scope.nix](.devops/nix/scope.nix)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [common/CMakeLists.txt](common/CMakeLists.txt)
- [docs/build.md](docs/build.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [flake.nix](flake.nix)
- [ggml/CMakeLists.txt](ggml/CMakeLists.txt)
- [ggml/cmake/ggml-config.cmake.in](ggml/cmake/ggml-config.cmake.in)
- [ggml/include/ggml-cpu.h](ggml/include/ggml-cpu.h)
- [ggml/src/CMakeLists.txt](ggml/src/CMakeLists.txt)
- [ggml/src/ggml-backend-reg.cpp](ggml/src/ggml-backend-reg.cpp)
- [ggml/src/ggml-cpu/CMakeLists.txt](ggml/src/ggml-cpu/CMakeLists.txt)
- [ggml/src/ggml-cpu/arch/arm/cpu-feats.cpp](ggml/src/ggml-cpu/arch/arm/cpu-feats.cpp)
- [ggml/src/ggml-cpu/ggml-cpu.cpp](ggml/src/ggml-cpu/ggml-cpu.cpp)
- [ggml/src/ggml-cpu/kleidiai/CMakeLists.txt](ggml/src/ggml-cpu/kleidiai/CMakeLists.txt)
- [ggml/src/ggml-cpu/kleidiai/kernels.cpp](ggml/src/ggml-cpu/kleidiai/kernels.cpp)
- [ggml/src/ggml-cpu/kleidiai/kernels.h](ggml/src/ggml-cpu/kleidiai/kernels.h)
- [ggml/src/ggml-cpu/kleidiai/kleidiai.cpp](ggml/src/ggml-cpu/kleidiai/kleidiai.cpp)
- [ggml/src/ggml-cuda/CMakeLists.txt](ggml/src/ggml-cuda/CMakeLists.txt)
- [ggml/src/ggml-feats.h](ggml/src/ggml-feats.h)
- [ggml/src/ggml-hip/CMakeLists.txt](ggml/src/ggml-hip/CMakeLists.txt)
- [ggml/src/ggml-musa/CMakeLists.txt](ggml/src/ggml-musa/CMakeLists.txt)
- [tools/server/CMakeLists.txt](tools/server/CMakeLists.txt)

</details>



## Purpose and Scope

This wiki page provides full technical documentation for building `llama.cpp` from source across various target platforms and hardware backends `[docs/build.md:1-140]`. It details the CMake configuration system, hardware acceleration options (`ggml-cuda`, `ggml-metal`, `ggml-vulkan`, `ggml-sycl`, `ggml-hip`, BLAS), cross-compilation toolchains in `cmake/`, pre-built package integrations, and the Nix flake packaging pipeline `[.devops/nix/package.nix]`, `[ggml/CMakeLists.txt:1-182]`.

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

Sources: `[ggml/CMakeLists.txt:1-52]`, `[CMakeLists.txt:1-49]`, `[ggml/src/ggml-backend-reg.cpp]`, `[docs/build.md:1-6]`

---

## 2. Prerequisites and Host Platform Requirements

| Component | Minimum Version | Role |
| --- | --- | --- |
| **CMake** | 3.14 | Build system configuration and generation `[ggml/CMakeLists.txt:1-3]` |
| **C++ Compiler** | C++17 support | Compiling `libllama` and `ggml` backends `[common/CMakeLists.txt:142]` |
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

Sources: `[docs/build.md:69-95]`, `[ggml/CMakeLists.txt:95-98]`, `[common/CMakeLists.txt:142]`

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

Hardware backends are registered dynamically via the backend registry system in `ggml/src/ggml-backend-reg.cpp`.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_CUDA["NVIDIA CUDA Backend"]
        NL_METAL["Apple Metal Backend"]
        NL_VULKAN["Vulkan Backend"]
        NL_HIP["AMD ROCm HIP Backend"]
    end

    subgraph "Code_Entity_Space"
        CE_CUDA["ggml_backend_cuda_reg()"]
        CE_METAL["ggml_backend_metal_reg()"]
        CE_VULKAN["ggml_backend_vk_reg()"]
        CE_HIP["ggml-hip CMake Target [ggml/src/ggml-hip/CMakeLists.txt:76-79]"]
    end

    NL_CUDA --> CE_CUDA
    NL_METAL --> CE_METAL
    NL_VULKAN --> CE_VULKAN
    NL_HIP --> CE_HIP
```
*Figure 4: Mapping of high-level backend names to registration functions and CMake build targets in code.*

### Backend Configuration Details

- **CUDA Backend**: Enabled via `-DGGML_CUDA=ON`. Configures `CMAKE_CUDA_ARCHITECTURES` (defaults to target compute capabilities such as 75, 80, 86, 89, 90, 120a) `[ggml/src/ggml-cuda/CMakeLists.txt:21-70]`. Supports CUDA Graphs via `-DGGML_CUDA_GRAPHS=ON` `[ggml/src/ggml-cuda/CMakeLists.txt:138-140]`.
- **Metal Backend**: Enabled by default on Apple platforms (`GGML_METAL_DEFAULT`) `[ggml/CMakeLists.txt:95-98]`. Controls shader embedding via package rules `[.devops/nix/package.nix]`.
- **HIP / ROCm Backend**: Enabled via `-DGGML_HIP=ON`. Requires ROCm and links against `hip`, `hipblas`, and `rocblas` `[ggml/src/ggml-hip/CMakeLists.txt:46-48]`.
- **Vulkan Backend**: Enabled via `-DGGML_VULKAN=ON`. Can be bypassed at runtime using the environment variable `GGML_DISABLE_VULKAN`.
- **BLAS Backend**: Enabled via `-DGGML_BLAS=ON` with vendor selection (`-DGGML_BLAS_VENDOR=OpenBLAS` or `Intel10_64lp`) `[docs/build.md:104-138]`.

Sources: `[ggml/src/ggml-cuda/CMakeLists.txt:21-140]`, `[ggml/src/ggml-hip/CMakeLists.txt:1-145]`, `[docs/build.md:96-140]`

---

## 5. Cross-Compilation and Toolchains

`llama.cpp` provides pre-configured cross-compilation toolchains and presets located in the `cmake/` directory and root configuration files `[CMakeLists.txt:151-153]`.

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
The Nix flake (`flake.nix`) and packaging script (`.devops/nix/package.nix`) support reproducible builds across CPU, CUDA, ROCm, Vulkan, and Web UI components `[.devops/nix/package.nix]`.

```mermaid
graph TD
    NixFlake["flake.nix"] --> Scope["scope.nix"]
    Scope --> PkgExpr["package.nix"]
    PkgExpr --> CMakeFlags["cmakeFlags CUDA/Metal/Vulkan/ROCm"]
    PkgExpr --> WebUI["NodeJS WebUI Builder"]
```
*Figure 5: Dependency and packaging structure of the Nix flake build pipeline.*

Sources: `[.devops/nix/package.nix]`, `[README.md:1-13]`

---

# Page: Basic Usage and Examples

# Basic Usage and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ecrc](.ecrc)
- [app/CMakeLists.txt](app/CMakeLists.txt)
- [app/llama.cpp](app/llama.cpp)
- [common/build-info.cpp.in](common/build-info.cpp.in)
- [common/build-info.h](common/build-info.h)
- [common/ngram-cache.cpp](common/ngram-cache.cpp)
- [common/ngram-cache.h](common/ngram-cache.h)
- [examples/batched.swift/Sources/main.swift](examples/batched.swift/Sources/main.swift)
- [examples/embedding/embedding.cpp](examples/embedding/embedding.cpp)
- [examples/llama.swiftui/llama.cpp.swift/LibLlama.swift](examples/llama.swiftui/llama.cpp.swift/LibLlama.swift)
- [examples/lookahead/lookahead.cpp](examples/lookahead/lookahead.cpp)
- [examples/lookup/lookup-create.cpp](examples/lookup/lookup-create.cpp)
- [examples/lookup/lookup-stats.cpp](examples/lookup/lookup-stats.cpp)
- [examples/lookup/lookup.cpp](examples/lookup/lookup.cpp)
- [examples/parallel/parallel.cpp](examples/parallel/parallel.cpp)
- [examples/retrieval/retrieval.cpp](examples/retrieval/retrieval.cpp)
- [examples/speculative/speculative.cpp](examples/speculative/speculative.cpp)
- [examples/test-cmake/.gitignore](examples/test-cmake/.gitignore)
- [examples/test-cmake/CMakeLists.txt](examples/test-cmake/CMakeLists.txt)
- [examples/test-cmake/README.md](examples/test-cmake/README.md)
- [examples/test-cmake/build.sh](examples/test-cmake/build.sh)
- [examples/test-cmake/test-cmake.cpp](examples/test-cmake/test-cmake.cpp)
- [src/llama-memory.cpp](src/llama-memory.cpp)
- [tests/llama-context/cases-kv.cpp](tests/llama-context/cases-kv.cpp)
- [tests/llama-context/cases-rs.cpp](tests/llama-context/cases-rs.cpp)
- [tests/llama-context/test-runner.cpp](tests/llama-context/test-runner.cpp)
- [tests/llama-context/test-util.cpp](tests/llama-context/test-util.cpp)
- [tests/test-batch-alloc.cpp](tests/test-batch-alloc.cpp)
- [tools/tuning/CMakeLists.txt](tools/tuning/CMakeLists.txt)

</details>



This page details how to run the primary user-facing programs in `llama.cpp`: the unified `llama` command router in `app/llama.cpp`, the `llama-cli` interactive tool, the `llama-server` HTTP daemon, diffusion command-line tools, and the comprehensive suite of example programs under `examples/`. It explains how each entry point parses parameters, initializes `libllama`, and drives the execution, batching, and sampling loops. Build instructions are covered in page 2.1 and parameter references in 2.3.

Sources: [app/llama.cpp:1-148](), [tools/cli/cli.cpp:33-68]()

---

## Unified Entry Point and Command Dispatch

The `llama` binary built from `app/llama.cpp` acts as a command router. The `main()` function reads `argv[1]`, compares it against the `cmds[]` table using matching logic, exports the selected name via the `LLAMA_APP_CMD` environment variable, and dispatches execution to the corresponding function pointer with adjusted argument counts (`argc - 1`, `argv + 1`) [app/llama.cpp:64-78](), [app/llama.cpp:114-127](), [app/llama.cpp:129-148]().

Each entry in the command table holds a `name`, description, alias list, a visibility flag, and a function pointer. Visible commands include `serve` (aliased to `server`), `cli` (aliased to `client`), `download` (aliased to `get`), and informational handlers like `version`, `licenses`, and `help`. Hidden commands cover utilities like `completion`, `bench`, `batched-bench`, `fit-params`, `quantize`, and `perplexity` [app/llama.cpp:49-56](), [app/llama.cpp:64-78]().

### Command Router Mapping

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

## Interactive and Server Interfaces

### `llama-cli` (`tools/cli/cli.cpp`)
The interactive command-line interface entry point `llama_cli(int argc, char ** argv)` initializes and executes text generation sessions:
1. Sets `params.verbosity = LOG_LEVEL_ERROR` to filter out verbose internal logs [tools/cli/cli.cpp:36]().
2. Invokes `common_init()` and parses arguments via `common_params_parse(argc, argv, params, LLAMA_EXAMPLE_CLI)` [tools/cli/cli.cpp:38-42]().
3. Initializes the backend and NUMA configuration with `llama_backend_init()` and `llama_numa_init(params.numa)` [tools/cli/cli.cpp:44-45]().
4. Registers signal handlers (`SIGINT`, `SIGTERM`) on Unix or platform-specific control handlers on Windows. The first interrupt sets `cli_context::interrupted()`, while a subsequent signal forces termination via `std::exit(130)` [tools/cli/cli.cpp:18-28](), [tools/cli/cli.cpp:47-59]().
5. Instantiates `cli_context ctx_cli(params)`, initializes context resources, and enters the execution loop via `run()` [tools/cli/cli.cpp:61-67]().

Sources: [tools/cli/cli.cpp:1-68]()

### `llama-server` (`tools/server/`)
The HTTP server daemon exposes an OpenAI/Anthropic-compatible API. Key architectural components include `server_context` (managing model state, KV cache pools, and request slots), `server_queue` (handling continuous batching and priority scheduling), and `server_task` (encapsulating distinct per-request instructions) [tools/server/server-context.cpp:1-204](), [tools/server/server-task.cpp:1-181](). The server parses parameters in `server_prepare_params()` [tools/server/server.cpp:115-167](), registers routing handlers in `server_register_routes()` [tools/server/server.cpp:170-171](), and monitors worker execution via `server_monitor` [tools/server/server-models.cpp:52-110]().

Sources: [tools/server/server-context.cpp:1-204](), [tools/server/server-models.cpp:52-110](), [tools/server/server.cpp:115-171]()

---

## Diffusion and Specialized CLI Tools

Llama.cpp includes specialized example applications defined in `common/common.h` under `enum llama_example`, such as `LLAMA_EXAMPLE_DIFFUSION` [common/common.h:109](), `LLAMA_EXAMPLE_TTS` [common/common.h:108](), and `LLAMA_EXAMPLE_MTMD` [common/common.h:105](). These binaries utilize specialized command parsers (`common_params_parser_init()`) to configure non-autoregressive or multimodal pipelines, integrating tensor generation loops with backend-specific memory management.

Sources: [common/arg.cpp:53-60](), [common/common.h:89-118]()

---

## Examples Directory Tour

### Embedding Pipeline (`examples/embedding/embedding.cpp`)
- Sets `params.embedding = true`. If `n_parallel == 1`, it forces `kv_unified = true` and assigns `n_parallel = llama_max_parallel_sequences()` [examples/embedding/embedding.cpp:108-120]().
- Enforces batch constraints: `n_batch >= n_ctx` and, for non-causal pooling, sets `n_ubatch = n_batch` [examples/embedding/embedding.cpp:123-131]().
- Splits input prompts using `split_lines()` on `params.embd_sep` [examples/embedding/embedding.cpp:14-28](), [examples/embedding/embedding.cpp:171]().
- `batch_decode()` clears context sequence memory via `llama_memory_clear()`, processes inputs using `llama_process()`, and extracts vectors using `llama_get_embeddings_ith()` or `llama_get_embeddings_seq()`, normalizing results with `common_embd_normalize()` [examples/embedding/embedding.cpp:37-72]().

Sources: [examples/embedding/embedding.cpp:14-190]()

### Retrieval Pipeline (`examples/retrieval/retrieval.cpp`)
- `chunk_file()` reads document streams in blocks, splitting on `chunk_separator` until size limits are reached [examples/retrieval/retrieval.cpp:17-76]().
- Configures mandatory parameters: `n_ubatch = n_batch` and `embedding = true` [examples/retrieval/retrieval.cpp:127-128]().
- `batch_process()` executes sequence encoding and normalizes vector outputs with `common_embd_normalize(..., 2)` [examples/retrieval/retrieval.cpp:85-113]().

Sources: [examples/retrieval/retrieval.cpp:17-202]()

### Speculative Execution and Lookups (`examples/lookup/lookup.cpp`, `lookup-stats.cpp`, `speculative.cpp`, `lookahead.cpp`)
Implements speculative execution using n-gram maps, caches, or secondary draft models:
- `common_ngram_cache_update()` records context n-grams from the prompt stream [common/ngram-cache.cpp:12-52]().
- `common_ngram_cache_draft()` suggests draft tokens using static and dynamic caches [common/ngram-cache.cpp:146-165]().
- `lookup.cpp` validates drafted tokens against target probabilities using `common_sampler_sample()` and cleans up unaccepted KV cache entries via `llama_memory_seq_rm()` [examples/lookup/lookup.cpp:119-198]().
- `speculative.cpp` requires `--model-draft`, enables `kv_unified` when `--parallel > 1`, and verifies vocabulary compatibility (matching vocab types, BOS/EOS tokens, and token representations from `SPEC_VOCAB_CHECK_START_TOKEN_ID`) [examples/speculative/speculative.cpp:44-170]().

Sources: [examples/lookup/lookup.cpp:18-203](), [examples/lookup/lookup-stats.cpp:16-160](), [examples/speculative/speculative.cpp:34-181](), [common/ngram-cache.cpp:12-165]()

### Parallel and Multi-Client Simulation (`examples/parallel/parallel.cpp`)
Demonstrates multi-client sharing of a single context pool. Allocates sequence slots and initializes per-client samplers using `common_sampler_init()` [examples/parallel/parallel.cpp:107-184]().

Sources: [examples/parallel/parallel.cpp:107-184]()

### Swift Bindings and Examples (`examples/batched.swift/`, `examples/llama.swiftui/`)
Demonstrates integration of `libllama` via Swift wrapper classes (`LlamaContext` in `LibLlama.swift` [examples/llama.swiftui/llama.cpp.swift/LibLlama.swift:20-87]()) and batched token generation pipelines (`examples/batched.swift/Sources/main.swift` [examples/batched.swift/Sources/main.swift:19-113]()).

Sources: [examples/batched.swift/Sources/main.swift:1-222](), [examples/llama.swiftui/llama.cpp.swift/LibLlama.swift:1-330]()

### Embedding Pipeline Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        U1["User executes embedding extraction"]
        U2["User executes document retrieval chunking"]
    end

    subgraph "Code_Entity_Space"
        EMAIN["examples/embedding/embedding.cpp::main"]
        BDEC["examples/embedding/embedding.cpp::batch_decode"]
        RMAIN["examples/retrieval/retrieval.cpp::main"]
        CFIL["examples/retrieval/retrieval.cpp::chunk_file"]
        PROC["llama_process()"]
        EMBN["common_embd_normalize()"]
    end

    U1 --> EMAIN
    EMAIN --> BDEC
    BDEC --> PROC
    BDEC --> EMBN
    U2 --> RMAIN
    RMAIN --> CFIL
    RMAIN --> PROC
```

Sources: [examples/embedding/embedding.cpp:37-140](), [examples/retrieval/retrieval.cpp:32-113]()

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

Sources: [tools/cli/cli.cpp:33-68](), [examples/embedding/embedding.cpp:37-72](), [examples/lookup/lookup.cpp:101-135]()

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
- [common/arg.h](common/arg.h)
- [common/common.cpp](common/common.cpp)
- [common/common.h](common/common.h)
- [common/download.cpp](common/download.cpp)
- [common/download.h](common/download.h)
- [common/file-lock.cpp](common/file-lock.cpp)
- [common/file-lock.h](common/file-lock.h)
- [common/hf-cache.cpp](common/hf-cache.cpp)
- [common/hf-cache.h](common/hf-cache.h)
- [common/http.h](common/http.h)
- [common/log.cpp](common/log.cpp)
- [common/log.h](common/log.h)
- [common/preset.cpp](common/preset.cpp)
- [common/preset.h](common/preset.h)
- [docs/preset.md](docs/preset.md)
- [include/llama.h](include/llama.h)
- [src/llama.cpp](src/llama.cpp)
- [tests/test-arg-parser.cpp](tests/test-arg-parser.cpp)
- [tests/test-log.cpp](tests/test-log.cpp)
- [tools/cli/README.md](tools/cli/README.md)
- [tools/cli/cli.cpp](tools/cli/cli.cpp)
- [tools/completion/README.md](tools/completion/README.md)
- [tools/server/README.md](tools/server/README.md)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-context.h](tools/server/server-context.h)
- [tools/server/server-cors-proxy.h](tools/server/server-cors-proxy.h)
- [tools/server/server-http.cpp](tools/server/server-http.cpp)
- [tools/server/server-http.h](tools/server/server-http.h)
- [tools/server/server-models.cpp](tools/server/server-models.cpp)
- [tools/server/server-models.h](tools/server/server-models.h)
- [tools/server/server-task.cpp](tools/server/server-task.cpp)
- [tools/server/server-task.h](tools/server/server-task.h)
- [tools/server/server.cpp](tools/server/server.cpp)
- [tools/server/tests/unit/test_proxy.py](tools/server/tests/unit/test_proxy.py)
- [tools/server/tests/unit/test_router.py](tools/server/tests/unit/test_router.py)
- [tools/server/tests/unit/test_security.py](tools/server/tests/unit/test_security.py)
- [tools/server/tests/utils.py](tools/server/tests/utils.py)

</details>



This page documents `llama.cpp`'s configuration and parameter system in technical detail. It covers common parameters that control model loading, inference context, CPU and GPU usage, and sampling behavior, as well as environment variables and the INI preset system enabling reusable and model-specific configurations.

Sources: [common/arg.cpp:1-61](), [common/common.h:1-11]()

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
- Preset files (INI format) may be automatically loaded, or explicitly specified; these apply key-value options that override environment variables [common/arg.cpp:13-15]().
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

- The preset component encapsulates a set of key-value options parsed from INI files or strings, and can apply these to `common_params` or dump them as CLI arguments [common/arg.cpp:13-15]().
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

- [conversion/__init__.py](conversion/__init__.py)
- [conversion/base.py](conversion/base.py)
- [convert_hf_to_gguf.py](convert_hf_to_gguf.py)
- [convert_hf_to_gguf_update.py](convert_hf_to_gguf_update.py)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [gguf-py/gguf/gguf_writer.py](gguf-py/gguf/gguf_writer.py)
- [gguf-py/gguf/tensor_mapping.py](gguf-py/gguf/tensor_mapping.py)
- [src/llama-arch.cpp](src/llama-arch.cpp)
- [src/llama-arch.h](src/llama-arch.h)
- [src/llama-batch.cpp](src/llama-batch.cpp)
- [src/llama-batch.h](src/llama-batch.h)
- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-cparams.h](src/llama-cparams.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-hparams.cpp](src/llama-hparams.cpp)
- [src/llama-hparams.h](src/llama-hparams.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory.h](src/llama-memory.h)
- [src/llama-model-saver.cpp](src/llama-model-saver.cpp)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/llama-vocab.cpp](src/llama-vocab.cpp)
- [src/llama-vocab.h](src/llama-vocab.h)
- [src/models/models.h](src/models/models.h)
- [tests/fusion/MTL.csv](tests/fusion/MTL.csv)
- [tests/test-kv-cache.cpp](tests/test-kv-cache.cpp)
- [tests/test-llama-archs.cpp](tests/test-llama-archs.cpp)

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

- [common/arg.cpp](common/arg.cpp)
- [common/common.cpp](common/common.cpp)
- [common/common.h](common/common.h)
- [common/http.h](common/http.h)
- [include/llama.h](include/llama.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/llama.cpp](src/llama.cpp)
- [tools/cli/README.md](tools/cli/README.md)
- [tools/cli/cli.cpp](tools/cli/cli.cpp)
- [tools/completion/README.md](tools/completion/README.md)
- [tools/server/README.md](tools/server/README.md)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-context.h](tools/server/server-context.h)
- [tools/server/server-cors-proxy.h](tools/server/server-cors-proxy.h)
- [tools/server/server-http.cpp](tools/server/server-http.cpp)
- [tools/server/server-http.h](tools/server/server-http.h)
- [tools/server/server-models.cpp](tools/server/server-models.cpp)
- [tools/server/server-models.h](tools/server/server-models.h)
- [tools/server/server-task.cpp](tools/server/server-task.cpp)
- [tools/server/server-task.h](tools/server/server-task.h)
- [tools/server/server.cpp](tools/server/server.cpp)
- [tools/server/tests/unit/test_proxy.py](tools/server/tests/unit/test_proxy.py)
- [tools/server/tests/unit/test_router.py](tools/server/tests/unit/test_router.py)
- [tools/server/tests/unit/test_security.py](tools/server/tests/unit/test_security.py)
- [tools/server/tests/utils.py](tools/server/tests/utils.py)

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

- [conversion/__init__.py](conversion/__init__.py)
- [conversion/base.py](conversion/base.py)
- [convert_hf_to_gguf.py](convert_hf_to_gguf.py)
- [convert_hf_to_gguf_update.py](convert_hf_to_gguf_update.py)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [gguf-py/gguf/gguf_writer.py](gguf-py/gguf/gguf_writer.py)
- [gguf-py/gguf/tensor_mapping.py](gguf-py/gguf/tensor_mapping.py)
- [src/llama-arch.cpp](src/llama-arch.cpp)
- [src/llama-arch.h](src/llama-arch.h)
- [src/llama-hparams.cpp](src/llama-hparams.cpp)
- [src/llama-hparams.h](src/llama-hparams.h)
- [src/llama-mmap.cpp](src/llama-mmap.cpp)
- [src/llama-mmap.h](src/llama-mmap.h)
- [src/llama-model-loader.cpp](src/llama-model-loader.cpp)
- [src/llama-model-loader.h](src/llama-model-loader.h)
- [src/llama-model-saver.cpp](src/llama-model-saver.cpp)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/llama-quant.cpp](src/llama-quant.cpp)
- [src/llama-vocab.cpp](src/llama-vocab.cpp)
- [src/llama-vocab.h](src/llama-vocab.h)
- [src/models/models.h](src/models/models.h)
- [tests/fusion/MTL.csv](tests/fusion/MTL.csv)
- [tests/test-llama-archs.cpp](tests/test-llama-archs.cpp)
- [tests/test-llama-mmap.cpp](tests/test-llama-mmap.cpp)

</details>



## Purpose and scope

This page follows model representation from GGUF metadata and tensor names to architecture-specific model construction in `llama.cpp`. It focuses on the architecture identifiers, model classes, metadata conventions, and loading-related components visible in the source codebase. [src/llama-model.cpp:1-23](), [src/llama-arch.h:9-21](), [gguf-py/gguf/constants.py:10-14]()

Sources: [src/llama-model.cpp:1-23](), [src/llama-arch.h:9-21](), [gguf-py/gguf/constants.py:10-14]()

---

## The `llama_model` Structure

### Overview

`llama_model` is the model-level entity used by architecture-specific implementations. The available model header establishes surrounding model types and dependencies, including vocabulary, hyperparameters, memory systems, and graph construction. Architecture classes implement methods such as `load_arch_hparams` and `load_arch_tensors` using `llama_model_loader`. [src/llama-model.h:1-20](), [src/models/models.h:167-171]()

The implementation incorporates the model loader, memory-mapping abstraction (`llama-mmap.h`), architecture definitions, and model-specific classes. [src/llama-model.cpp:1-23](), [src/models/models.h:133-144]()

Sources: [src/llama-model.h:1-20](), [src/llama-model.cpp:1-23](), [src/models/models.h:133-171]()

### Model-related types

| Type or component | Role established by the source |
|---|---|
| `llama_model` | Forward-declared model type; architecture-specific instances are created by `llama_model_mapping`. [src/llama-model.h:17-20](), [src/llama-model.cpp:43-49]() |
| `llama_model_loader` | Loader type passed to architecture model methods such as `load_arch_hparams` and `load_arch_tensors`. [src/llama-model.h:17-20](), [src/models/models.h:135-136]() |
| `llama_vocab` | Included by the model header as a model-related type for tokenization representation. [src/llama-model.h:3-8]() |
| `llama_hparams` | Hyperparameters structure holding configuration parameters like dimensions, layers, and SSM settings. [src/llama-model.h:3-8](), [src/models/models.h:133-144]() |
| `llm_arch` | Architecture enum used by the architecture-dispatch function `llama_model_mapping`. [src/llama-arch.h:13-21](), [src/llama-model.cpp:43-49]() |
| `llm_type` | Enum for model size and variant labels, including dense and expert-model labels. [src/llama-model.h:23-163]() |

Sources: [src/llama-model.h:3-163](), [src/llama-model.cpp:43-49](), [src/models/models.h:133-144]()

### Architecture model classes

`llama_model_mapping` takes an `llm_arch` and `llama_model_params`, then instantiates the corresponding concrete class within a `switch` statement. Supported mappings include `LLM_ARCH_LLAMA` to `llama_model_llama`, `LLM_ARCH_LLAMA4` to `llama_model_llama4`, and `LLM_ARCH_FALCON` to `llama_model_falcon`. [src/llama-model.cpp:43-50](), [src/llama-model.cpp:63-64]()

Concrete architecture classes inherit from base model structures and implement loading routines using `llama_model_loader`. [src/models/models.h:133-144]()

Sources: [src/llama-model.cpp:43-64](), [src/models/models.h:133-144]()

### Model and architecture relationship

Title: "Architecture Selection and Model Class"

```mermaid
graph LR
    arch["llm_arch"] --> mapping["llama_model_mapping"]
    params["llama_model_params"] --> mapping
    mapping --> llama["llama_model_llama"]
    mapping --> llama4["llama_model_llama4"]
    mapping --> falcon["llama_model_falcon"]
```

Sources: [src/llama-model.cpp:43-64]()

---

## Model Loading Pipeline

### Data flow overview

Model loading starts by parsing GGUF file headers, metadata key-value pairs, and tensor descriptors via `llama_model_loader`. The architecture type (`general.architecture`) determines the target `llm_arch` enum value, which `llama_model_mapping` uses to construct the appropriate architecture model class. [src/llama-model.cpp:43-49](), [gguf-py/gguf/constants.py:21-28]()

GGUF defines metadata keys and format specifications in `gguf-py/gguf/constants.py`, mapping architectural parameters like `{arch}.block_count`, `{arch}.vocab_size`, and architecture-specific extensions. [gguf-py/gguf/constants.py:10-14](), [gguf-py/gguf/constants.py:21-28](), [gguf-py/gguf/constants.py:108-116]()

Sources: [src/llama-model.cpp:43-49](), [gguf-py/gguf/constants.py:10-14](), [gguf-py/gguf/constants.py:21-28](), [gguf-py/gguf/constants.py:108-116]()

### Loading components and evidence

| Component | Role in Loading Pipeline |
|---|---|
| `llama_model_loader` | Parses GGUF file structures, metadata, and tensor layouts, providing helper methods to architecture loaders. [src/llama-model.cpp:9](), [src/models/models.h:135-136]() |
| `llama_mmap` | Manages memory-mapped file regions for zero-copy tensor weight access. [src/llama-model.cpp:7]() |
| `llama_model_mapping` | Dispatches model construction from `llm_arch` to concrete subclasses. [src/llama-model.cpp:43-50]() |
| `load_arch_hparams` | Architecture-specific method parsing hyperparameter keys. [src/models/models.h:135]() |
| `load_arch_tensors` | Architecture-specific method creating graph tensors. [src/models/models.h:136]() |

Sources: [src/llama-model.cpp:7-9](), [src/llama-model.cpp:43-50](), [src/models/models.h:133-144]()

### Loader and architecture handoff

Title: "Loading Components and Architecture Handoff"

```mermaid
sequenceDiagram
    participant GGUF as "GGUF file & tensors"
    participant Loader as "llama_model_loader"
    participant Dispatch as "llama_model_mapping"
    participant ModelImpl as "llama_model_llama"
    participant Mmap as "llama-mmap.h"

    GGUF->>Loader: "Parse metadata and tensor offsets"
    Loader->>Dispatch: "Extract general.architecture"
    Dispatch->>ModelImpl: "Instantiate architecture class"
    ModelImpl->>Loader: "load_arch_hparams(ml)"
    ModelImpl->>Loader: "load_arch_tensors(ml)"
    ModelImpl->>Mmap: "Map tensor weight buffers"
```

Sources: [src/llama-model.cpp:7-10](), [src/llama-model.cpp:43-50](), [src/models/models.h:133-144]()

---

## Architecture Detection and Registry

### Architecture identifiers

The C++ architecture enum is `llm_arch`. The GGUF metadata convention stores the string identifier under `"general.architecture"`, mapped in code via architecture registration and string conversion functions. [src/llama-arch.h:13-195](), [gguf-py/gguf/constants.py:21-28](), [src/llama-arch.cpp:9-133]()

Python conversion modules use `ModelBase` subclasses to map HuggingFace architecture names to GGUF model types. [convert_hf_to_gguf.py:18-27]()

Sources: [src/llama-arch.h:13-195](), [gguf-py/gguf/constants.py:21-28](), [src/llama-arch.cpp:9-133](), [convert_hf_to_gguf.py:18-27]()

### Architecture dispatch examples

| GGUF architecture name | C++ enum | Model class selected in dispatch |
|---|---|---|
| `"llama"` | `LLM_ARCH_LLAMA` | `llama_model_llama` [src/llama-model.cpp:47-48]() |
| `"llama4"` | `LLM_ARCH_LLAMA4` | `llama_model_llama4` [src/llama-model.cpp:49-50]() |
| `"falcon"` | `LLM_ARCH_FALCON` | `llama_model_falcon` [src/llama-model.cpp:63-64]() |
| `"mamba"` | `LLM_ARCH_MAMBA` | `llama_model_mamba` [src/llama-model.cpp:177-178]() |

Sources: [src/llama-model.cpp:47-178]()

### Architecture registry diagram: metadata name to code entities

Title: "GGUF Architecture Name to C++ Dispatch"

```mermaid
graph LR
    key["general.architecture"] --> name["GGUF string e.g. llama or falcon"]
    name --> registry["LLM_ARCH_NAMES mapping"]
    registry --> enum["llm_arch enum"]
    enum --> dispatch["llama_model_mapping"]
    dispatch --> llamaClass["llama_model_llama"]
    dispatch --> falconClass["llama_model_falcon"]
```

Sources: [gguf-py/gguf/constants.py:21-28](), [src/llama-arch.h:13-21](), [src/llama-model.cpp:43-64]()

---

## Memory Mapping and Tensor Storage

### `llama_mmap`

Memory mapping is handled via `llama-mmap.h` integration in `llama-model.cpp`, enabling direct file descriptor mapping of weight data into virtual memory for efficient zero-copy tensor evaluation. [src/llama-model.cpp:7-10]()

Sources: [src/llama-model.cpp:7-10]()

### Tensor names and roles

During model conversion and loading, tensor names are mapped between source frameworks (such as PyTorch/HuggingFace) and GGUF tensor roles (`MODEL_TENSOR`). For instance, token embeddings and output projections are mapped via `TensorNameMap`. [gguf-py/gguf/tensor_mapping.py:8-96]()

Sources: [gguf-py/gguf/tensor_mapping.py:8-96]()

### Tensor naming diagram: conversion-side name mapping

Title: "Source Tensor Names to GGUF Tensor Roles"

```mermaid
graph LR
    source["PyTorch Tensor Names e.g. transformer.wte"]
    source --> mod["TensorNameMap.mappings_cfg in gguf-py/gguf/tensor_mapping.py"]
    mod --> role["MODEL_TENSOR roles e.g. TOKEN_EMBD"]
    role --> gguf["GGUF Binary Tensor Storage"]
```

Sources: [gguf-py/gguf/tensor_mapping.py:8-40]()

---

## Architecture Registry and Hyperparameter Mapping

### GGUF metadata keys and `llm_kv`

The C++ backend defines keys through `llm_kv` enumeration matching GGUF metadata specifications. Python constants in `gguf-py/gguf/constants.py` define corresponding templates like `{arch}.block_count`, `{arch}.vocab_size`, and specialized parameters. [gguf-py/gguf/constants.py:108-135](), [src/llama-arch.h:197-255]()

Sources: [gguf-py/gguf/constants.py:108-135](), [src/llama-arch.h:197-255]()

### Representative metadata keys

| GGUF key template | C++ identifier | Meaning indicated by key |
|---|---|---|
| `"general.architecture"` | `LLM_KV_GENERAL_ARCHITECTURE` | Base model architecture identifier [gguf-py/gguf/constants.py:21-28]() |
| `"{arch}.vocab_size"` | `LLM_KV_VOCAB_SIZE` | Vocabulary size [gguf-py/gguf/constants.py:108-111]() |
| `"{arch}.block_count"` | `LLM_KV_BLOCK_COUNT` | Number of transformer/model blocks [gguf-py/gguf/constants.py:115]() |
| `"{arch}.expert_count"` | `LLM_KV_EXPERT_COUNT` | Number of Mixture-of-Experts [gguf-py/gguf/constants.py:123-129]() |

Sources: [gguf-py/gguf/constants.py:21-135](), [src/llama-arch.h:197-255]()

### Metadata mapping diagram: GGUF keys to C++ identifiers

Title: "GGUF Metadata Key Templates and Internal Identifiers"

```mermaid
graph LR
    ggufKey["{arch}.block_count"] --> constants["Keys.LLM.BLOCK_COUNT"]
    constants --> ml["llama_model_loader::get_key"]
    ml --> hp["hparams.n_layer in src/llama-hparams.cpp"]
```

Sources: [gguf-py/gguf/constants.py:115]()

---

## Model Representation in Computation Graphs

### Architecture-specific tensor loading

Architecture implementations define block loading routines that instantiate GGML tensors for attention, normalization, FFN, and recurrent states. Each concrete model class implements `build_arch_graph` to construct the execution graph via `llm_graph_context`. [src/models/models.h:133-144]()

Sources: [src/models/models.h:133-144]()

### Layer tensor diagram

Title: "Model Trunk and Block Tensors"

```mermaid
graph LR
    model["llama_model_base::load_tensors"] --> trunk["load_block_trunk"]
    trunk --> norm["attn_norm & ffn_norm"]
    trunk --> attn["Attention tensors: qkv, wo"]
    trunk --> ffn["FFN tensors: gate, up, down"]
```

Sources: [src/models/models.h:133-144]()

---

## Model Loading and Representation: Overall Architecture Diagram

Title: "GGUF, Architecture Dispatch, and Model Components"

```mermaid
graph TD
    gguf["GGUF file format"] --> loader["llama_model_loader"]
    loader --> metadata["Read architecture & hyperparameters"]
    metadata --> dispatch["llama_model_mapping"]
    dispatch --> modelImpl["Concrete Model Class e.g. llama_model_llama"]
    modelImpl --> hparams["load_arch_hparams"]
    modelImpl --> tensors["load_arch_tensors"]
    tensors --> ggml["GGML Tensors & Computation Graph"]
    loader --> mmap["llama_mmap file mapping"]
```

Sources: [src/llama-model.cpp:7-50](), [src/models/models.h:133-144](), [gguf-py/gguf/constants.py:10-28]()

---

# Page: Tokenization and Vocabulary

# Tokenization and Vocabulary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conversion/__init__.py](conversion/__init__.py)
- [conversion/base.py](conversion/base.py)
- [conversion/nemotron.py](conversion/nemotron.py)
- [convert_hf_to_gguf.py](convert_hf_to_gguf.py)
- [convert_hf_to_gguf_update.py](convert_hf_to_gguf_update.py)
- [examples/model-conversion/requirements.txt](examples/model-conversion/requirements.txt)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [gguf-py/gguf/gguf_writer.py](gguf-py/gguf/gguf_writer.py)
- [gguf-py/gguf/tensor_mapping.py](gguf-py/gguf/tensor_mapping.py)
- [gguf-py/gguf/vocab.py](gguf-py/gguf/vocab.py)
- [requirements.txt](requirements.txt)
- [requirements/requirements-convert_hf_to_gguf.txt](requirements/requirements-convert_hf_to_gguf.txt)
- [requirements/requirements-convert_hf_to_gguf_update.txt](requirements/requirements-convert_hf_to_gguf_update.txt)
- [requirements/requirements-convert_llama_ggml_to_gguf.txt](requirements/requirements-convert_llama_ggml_to_gguf.txt)
- [requirements/requirements-convert_lora_to_gguf.txt](requirements/requirements-convert_lora_to_gguf.txt)
- [scripts/check-requirements.sh](scripts/check-requirements.sh)
- [src/llama-arch.cpp](src/llama-arch.cpp)
- [src/llama-arch.h](src/llama-arch.h)
- [src/llama-hparams.cpp](src/llama-hparams.cpp)
- [src/llama-hparams.h](src/llama-hparams.h)
- [src/llama-model-saver.cpp](src/llama-model-saver.cpp)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/llama-vocab.cpp](src/llama-vocab.cpp)
- [src/llama-vocab.h](src/llama-vocab.h)
- [src/models/models.h](src/models/models.h)
- [src/unicode.cpp](src/unicode.cpp)
- [src/unicode.h](src/unicode.h)
- [tests/fusion/MTL.csv](tests/fusion/MTL.csv)
- [tests/test-llama-archs.cpp](tests/test-llama-archs.cpp)
- [tests/test-unicode.cpp](tests/test-unicode.cpp)
- [tools/mtmd/requirements.txt](tools/mtmd/requirements.txt)

</details>



This page covers the `llama_vocab` subsystem: how vocabulary and tokenizer configuration are stored in GGUF files, the supported tokenizer algorithms (SPM/BPE/WPM/UGM), token attribute types, and the implementation of text encoding and decoding. It also discusses Unicode handling and pre-tokenizer hashes used during model conversion.

For how the vocabulary's embedding tensor is used during inference, see [Model Loading and Representation](3.2). For the Jinja chat template system that operates above tokenization, see [Chat Templates and Message Parsing](3.9).

Sources: [src/llama-vocab.cpp:1-112](), [convert_hf_to_gguf_update.py:28-34]()

---

## Overview

The tokenization subsystem converts raw text strings into integer token IDs (encoding) and vice versa (detokenization). The cornerstone is the `llama_vocab` structure, which encapsulates vocabulary data and owns the tokenizer implementation. This vocabulary is loaded from the GGUF file's metadata section as part of the model loading process.

The following diagram bridges natural language text inputs to code entities within the vocabulary subsystem:

Title: Natural Language to Code Entity Mapping
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL["RawTextString"]
    end

    subgraph MetadataSpace["Metadata Space"]
        GK["GGUFFileMetadata"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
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

The vocabulary and tokenizer configuration metadata are embedded in the GGUF file's key-value section, typically under the prefix `tokenizer.ggml.*`. This metadata is authored by the conversion process (`convert_hf_to_gguf.py`) through the `GGUFWriter` utility class [gguf-py/gguf/gguf_writer.py:67-116]().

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

Sources: [src/llama-vocab.cpp:1-50](), [convert_hf_to_gguf_update.py:28-34]()

---

## Tokenizer Types

The tokenizer algorithm in use is indicated by the `tokenizer.ggml.model` metadata field and determines the tokenization methodology. As defined in `convert_hf_to_gguf_update.py`, tokenizer types map across `SPM`, `BPE`, `WPM`, and `UGM` [convert_hf_to_gguf_update.py:28-34]().

| GGUF Model String | Tokenizer Algorithm               | Representative Models                   |
|-------------------|----------------------------------|-----------------------------------------|
| `llama`           | SentencePiece Model (SPM) (score-based BPE) | LLaMA 1/2, Mistral v0.1, Phi-3         |
| `gpt2`            | Byte Pair Encoding (BPE)          | LLaMA 3, Qwen, DeepSeek, GPT-2          |
| `bert`            | WordPiece Model (WPM)             | BERT, Jina-v2-en                     |
| `t5`              | Unigram Language Model (UGM)      | T5                                  |
| `rwkv`            | Greedy longest-match trie         | RWKV                                |
| `tekken`          | Mistral-specific BPE              | Mistral v3, Tekken                    |

Sources: [src/llama-vocab.cpp:70-280](), [convert_hf_to_gguf_update.py:28-34]()

---

### SentencePiece (SPM)

SentencePiece tokenizer is implemented primarily by the `llm_tokenizer_spm_session` class, which uses a priority queue to iteratively merge byte pairs into tokens based on frequency scores [src/llama-vocab.cpp:109-136]().

Steps in SPM tokenization:

1. The input text is split into UTF-8 characters, each represented as an `llm_symbol` node linked by `prev`/`next` indices [src/llama-vocab.cpp:113-126]().
2. Adjacent symbol pairs are scored if they represent tokens in the vocabulary, and these bigrams are inserted into a max-priority queue (`llm_bigram_spm::queue`) [src/llama-vocab.cpp:128-132]().
3. The top-scoring bigrams are merged into larger symbols iteratively until no further merges produce known tokens [src/llama-vocab.cpp:134-162]().
4. Remaining symbols with no corresponding token are split recursively into byte-level tokens inside `resegment()` [src/llama-vocab.cpp:172-202]().

Key functions of interest are `tokenize()`, `try_add_bigram()`, and `resegment()` within `llm_tokenizer_spm_session` in [src/llama-vocab.cpp:112-202]().

Sources: [src/llama-vocab.cpp:109-223]()

---

### Byte Pair Encoding (BPE)

Byte Pair Encoding uses merge tables (`tokenizer.ggml.merges`) for deterministic token merges precomputed during tokenizer creation.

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

Sources: [src/llama-vocab.cpp:70-110](), [convert_hf_to_gguf_update.py:35-84]()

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
- Provides APIs for encoding (`llama_tokenize`) and decoding (`llama_detokenize`) text [src/llama-vocab.cpp:110-170]().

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

This infrastructure enables tokenizers like SPM to correctly segment texts containing characters across various languages, emojis, and symbols.

Sources: [src/llama-vocab.cpp:8-8]()

---

## Vocabulary Conversion and Pre-tokenizer Hashes

When converting models to GGUF format, tokenizer configurations are extracted and converted with care:

- Special tokens such as BOS, EOS, UNK, and PAD are identified and stored in GGUF metadata.
- The tokenizer algorithm and pre-tokenizer variant name (`tokenizer.ggml.model` and `tokenizer.ggml.pre`) are recorded.
- The tokens list, merge rules, and token scores are serialized using `GGUFWriter` [gguf-py/gguf/gguf_writer.py:67-203]().
- Pre-tokenizer fingerprint hashes are used to verify and version pre-tokenizer variants across model updates [convert_hf_to_gguf_update.py:35-84]().

Sources: [src/llama-vocab.cpp:1-50](), [convert_hf_to_gguf_update.py:35-84]()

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
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["RawTextUTF8Input"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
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
- [convert_hf_to_gguf_update.py:1-118]()
- [src/unicode.h:1-111]()

---

# Page: Inference Context and Orchestration

# Inference Context and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-batch.cpp](src/llama-batch.cpp)
- [src/llama-batch.h](src/llama-batch.h)
- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-cparams.h](src/llama-cparams.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory.h](src/llama-memory.h)
- [tests/test-kv-cache.cpp](tests/test-kv-cache.cpp)

</details>



This page documents the `llama_context` class (`[src/llama-context.h:45]()`), its lifecycle, parameter management, and how it orchestrates model inference including the decode/encode pipeline. The inference context is the core runtime environment managing memory, computation scheduling, batch processing, and interaction with the loaded model.

For related information, see:

- **Model Loading and Representation [3.2]()** for `llama_model` lifecycle and data structures.
- **Batch Processing Pipeline [3.5]()** for batching subsystems (`llama_batch`, `llama_ubatch`) (`[src/llama-batch.h:17]()`).
- **Memory Management and KV Cache [3.6]()** for caching and memory allocation (`[src/llama-memory.h:104]()`).
- **Computation Graph Building [3.7]()** for graph construction and reuse (`[src/llama-graph.h]()`).
- **Token Sampling and Generation [3.8]()** for sampling strategies (`[src/llama-sampler.h]()`).

Sources: `[src/llama-context.h:45-51]`, `[src/llama-context.cpp:163-188]()`

---

## Overview and Architecture

The `llama_context` class (`[src/llama-context.h:45]()`) encapsulates all state and resources required to perform inference on one or multiple sequences with a given loaded model. It manages the lifecycle from input batch preparation, memory and KV cache allocation, graph compilation, execution scheduling, to output extraction and sampling (`[src/llama-context.cpp:163-188]()`).

### Key Responsibilities

- **Parameter Management**: Merges user-supplied context parameters (`llama_context_params`) with static model hyperparameters (`llama_hparams`) to create an internal inference parameters structure (`llama_cparams`) (`[src/llama-context.cpp:163-188]()`, `[src/llama-cparams.h:10-75]()`).
- **Resource Orchestration**: Owns the batch allocator (`llama_batch_allocr`) for splitting and sanitizing input into micro-batches (`[src/llama-context.cpp:170-171]()`, `[src/llama-batch.h:17]()`), a polymorphic memory interface (`llama_memory_i`) used by various memory systems including the KV cache (`[src/llama-memory.h:104-160]()`), and the backend scheduler (`ggml_backend_sched_t`) for asynchronous computation (`[src/llama-context.h:66]()`).
- **Graph Execution**: Builds or reuses `llm_graph_result` objects representing computation graphs for sub-batches (ubatches), manages inputs, executes graphs asynchronously, and processes outputs (`[src/llama-context.h:157-162]()`).
- **Adapter Coordination**: Manages LoRA adapter sets and control vectors (`cvec`), enabling dynamic modification of model weights during inference (`[src/llama-context.cpp:167-168]()`, `[src/llama-context.h:142-152]()`).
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

Sources: `[src/llama-context.h:45-141]`, `[src/llama-context.cpp:163-188]()`

---

## Context Parameters

The `llama_context` constructor deeply initializes the inference context by merging user input parameters with the model’s hyperparameters. It enforces constraints like maximum number of sequences (`n_seq_max`), and applies scaling rules for rotary positional embeddings (RoPE) and YaRN factors (`[src/llama-context.cpp:163-188]()`, `[src/llama-cparams.h:10-75]()`).

Key processed parameters include:

| Parameter | Type | Description | Code Reference |
| :---------------------- | :--------- | :-------------------------------------------------------------------------- | :--------------------------- |
| `n_ctx` | `uint32_t` | Context window size; defaults to the model's training context if 0 | `[src/llama-cparams.h:10-11]()` |
| `n_batch` | `uint32_t` | Logical tokens processed per batch | `[src/llama-cparams.h:13]()` |
| `n_ubatch` | `uint32_t` | Micro-batch chunk size for graph execution | `[src/llama-cparams.h:14]()` |
| `n_seq_max` | `uint32_t` | Maximum sequences supported concurrently | `[src/llama-cparams.h:15]()` |
| `n_threads`, `n_threads_batch` | `int32_t` | Threads count for inference and batching | `[src/llama-cparams.h:19-20]()` |
| `rope_freq_base`, `rope_freq_scale` | `float` | RoPE frequency base and scale factors for dynamic positional embeddings | `[src/llama-cparams.h:24-25]()` |
| `ctx_type` | `enum` | Context type (default or MTP) affecting graph structure | `[src/llama-cparams.h:64]()` |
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

Sources: `[src/llama-context.cpp:163-188]`, `[src/llama-cparams.h:10-75]()`

---

## Inference Orchestration

The `llama_context` orchestrates execution by transforming a logical batch of tokens and sequences into model outputs. It manages batching, memory updates, graph building/reuse, backend scheduling, and output stitching (`[src/llama-context.h:157-168]()`).

### Decode and Encode Pipeline

- The core client-facing entry points for inference are the `decode()` and `encode()` methods which process a `llama_batch_ext` or `llama_batch` representing tokens or embeddings (`[src/llama-context.h:163-168]()`).
- The batch allocator (`llama_batch_allocr`) sanitizes and prepares input into micro-batches (`llama_ubatch`) (`[src/llama-context.cpp:170-171]()`, `[src/llama-batch.h:17]()`).
- The memory interface (`llama_memory_i`) splits the batch into micro-batches, prepares KV cache slots, and maintains memory state through a `llama_memory_context_i` instance (`[src/llama-memory.h:82-98]()`).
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

Sources: `[src/llama-context.h:157-168]`, `[src/llama-memory.h:104-130]()`

---

### The `process_ubatch()` Core Kernel

The `process_ubatch()` method executes the core processing step for each micro-batch (`llama_ubatch`). Its workflow includes:

- Applying the memory context to update KV cache and memory structures before computation (`mctx->apply()`) (`[src/llama-context.h:157-162]()`).
- Checking if an existing compatible computation graph can be reused for this ubatch to improve efficiency (`[src/llama-context.h:157-162]()`).
- Setting input tensors like tokens, positional embeddings, attention masks, and optionally hidden states using polymorphic input wrappers (`[src/llama-context.h:157-162]()`, `[src/llama-graph.h:107-130]()`).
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

Sources: `[src/llama-context.h:157-162]`, `[src/llama-graph.h:107-130]()`

---

## State and Adapter Management

### LoRA Adapters and Control Vectors

- The context manages sets of LoRA adapters dynamically modulating model weights at different layers. These are stored in `llama_adapter_loras` objects owned per context (`[src/llama-context.cpp:168]()`).
- Control vectors (`cvec`), held in `llama_adapter_cvec`, can be set or updated dynamically via `set_adapter_cvec()` to inject activation-level modification signals used in adapter or inference-time control (`[src/llama-context.h:146-152]()`, `[src/llama-context.cpp:167]()`).

### State Serialization

- The runtime state including RNG, KV cache, logits, and LoRA adapters is serializable for checkpointing or resumption:
  - `state_get_size()`, `state_get_data()`, `state_set_data()` handle full context serialization (`[src/llama-context.h:174-177]()`).
  - Sequence-specific save/load methods enable fine-grained state management by sequence ID (`[src/llama-context.h:178-182]()`).

Sources: `[src/llama-context.h:142-205]`, `[src/llama-context.cpp:167-168]()`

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

Sources: `[src/llama-context.h:163-168]`, `[src/llama-graph.h:107-130]()`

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
        EmbdHIn["llm_graph_input_embd_h"]
    end

    subgraph "GGML_Tensors"
        TokensT["tokens_ggml_tensor"]
        PosT["pos_ggml_tensor"]
        AttnScaleT["attn_scale_ggml_tensor"]
        HT["h_ggml_tensor"]
    end

    PU --> EmbdIn
    PU --> PosIn
    PU --> AttnTempIn
    PU --> EmbdHIn

    EmbdIn --> TokensT
    PosIn --> PosT
    AttnTempIn --> AttnScaleT
    EmbdHIn --> HT
```

Sources: `[src/llama-context.h:157-162]`, `[src/llama-graph.h:133-173]()`

---

# Summary

The `llama_context` encapsulates the entire inference state and flow within `llama.cpp`. It integrates batch input handling, KV cache and memory management, graph construction and reuse, backend scheduler orchestration, and output extraction. Its lifecycle spans from parameter initialization through stepwise decode/encode calls, enabling scalable, efficient processing of multiple sequences and diverse model architectures. The polymorphic design around memory and graph inputs allows seamless support for adapter layers, fused operations, and evolving model features.

Sources: `[src/llama-context.cpp:163-188]`, `[src/llama-context.h:45-213]()`

---

# Page: Batch Processing Pipeline

# Batch Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/batched.swift/Sources/main.swift](examples/batched.swift/Sources/main.swift)
- [examples/llama.swiftui/llama.cpp.swift/LibLlama.swift](examples/llama.swiftui/llama.cpp.swift/LibLlama.swift)
- [src/llama-batch.cpp](src/llama-batch.cpp)
- [src/llama-batch.h](src/llama-batch.h)
- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-cparams.h](src/llama-cparams.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory.cpp](src/llama-memory.cpp)
- [src/llama-memory.h](src/llama-memory.h)
- [tests/llama-context/cases-kv.cpp](tests/llama-context/cases-kv.cpp)
- [tests/llama-context/cases-rs.cpp](tests/llama-context/cases-rs.cpp)
- [tests/llama-context/test-runner.cpp](tests/llama-context/test-runner.cpp)
- [tests/llama-context/test-util.cpp](tests/llama-context/test-util.cpp)
- [tests/test-batch-alloc.cpp](tests/test-batch-alloc.cpp)
- [tests/test-kv-cache.cpp](tests/test-kv-cache.cpp)

</details>



## Purpose and Scope

This page covers the batch processing pipeline in `llama.cpp`: how external input batches are represented (`llama_batch_ext`), validated and flattened by the batch allocator (`llama_batch_allocr`), split into micro-batches (`llama_ubatch`), and consumed by `llama_context` during `decode`/`encode`. It also covers how mixed token/embedding rows, multi-section positions (M-RoPE), and sequence-set tracking enable continuous batching and parallel decoding.

Core symbols:

- `llama_batch_ext` — the extended input batch container for tokens, embeddings, positions, sequence IDs, and output flags [src/llama-batch.h:102-133]()
- `llama_batch_allocr` — validator, flattener, and splitter [src/llama-batch.h:13-15](), [src/llama-batch.cpp:15-26]()
- `llama_ubatch` — the micro-batch passed to graph building [src/llama-batch.h:17-88]()
- `llama_context::decode` / `encode` / `process_ubatch` — the consumer execution loop [src/llama-context.h:157-168]()

For graph construction see [3.7 Computation Graph Building](); for KV/memory internals see [3.6 Memory Management and KV Cache](); for the overall lifecycle see [3.4 Inference Context and Orchestration]().

Sources: [src/llama-batch.h:1-17](), [src/llama-batch.cpp:1-26](), [src/llama-context.h:157-168](), [src/llama-context.cpp:174-188]()

---

## `llama_batch_ext`: The Input Batch

`llama_batch_ext` is the public-facing batch container. It holds a vector of `token` entries plus flat `embd` and `state` buffers [src/llama-batch.h:102-133](). Each entry carries an identifier, an optional embedding offset, optional state offset, an output flag, a decision order, a set of sequence IDs, and `GGML_MROPE_SECTIONS` positions [src/llama-batch.h:116-129]().

Diagram: Batch Container Code Entity Mapping
```mermaid
graph TB
subgraph CodeEntitySpace
    BE["llama_batch_ext"]
    NTM["n_tokens_max"]
    NEI["n_embd_inp"]
    NEIE["n_embd_inp_enc"]
    NES["n_embd_state"]
    NSM["n_seq_max"]
    MEM["mem"]
    NV["n_vocab"]
    TOKS["tokens"]
    EMBD["embd"]
    STATE["state"]
    TOK["token"]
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
| `n_tokens_max` | Capacity bound for `tokens` [src/llama-batch.h:103]() |
| `n_embd_inp` / `n_embd_inp_enc` | Decoder vs encoder embedding row width (encoder used e.g. for eagle3/dflash features) [src/llama-batch.h:104-105]() |
| `n_embd_state` | Width of optional carried hidden state (MTP), 0 if unused [src/llama-batch.h:106]() |
| `n_seq_max` | Maximum concurrent sequence IDs [src/llama-batch.h:107]() |
| `mem` | Memory used for position inference [src/llama-batch.h:108]() |
| `tokens[i].pos` | `GGML_MROPE_SECTIONS` positions per entry, default `{0,0,0,0}` [src/llama-batch.h:128]() |
| `tokens[i].decision_order` | Ordering hint used by sampling/output selection [src/llama-batch.h:125]() |

Construction and mutation go through `add_token`, `add_seq`, `set_token_id`, `set_token_embd`, `set_token_state`, `set_token_pos`, `set_output`, and `set_decision_order` [src/llama-batch.h:146-170](). An embedding-based entry is recorded via `has_embd`/`embd_off`, and the row width is latched in `n_embd` by the first `set_token_embd` [src/llama-batch.h:118-120](), [src/llama-batch.h:114]().

Sources: [src/llama-batch.h:102-170]()

---

## `llama_batch_allocr`: Validation and Flattening

`llama_batch_allocr::init` consumes a `llama_batch_ext` and produces flat internal arrays [src/llama-batch.h:13-15](), [src/llama-batch.cpp:28-31](). Its steps:

1. **Classify entries.** Each entry is token-only, embd-only, or both. Entries with neither are rejected; all entries must agree on state-embedding presence; "both" entries cannot mix with others [src/llama-batch.cpp:58-109]().
2. **Mixed-batch gate.** A batch with both token-only and embd-only rows is rejected unless the allocator was constructed with `allow_mixed` [src/llama-batch.cpp:111-116]().
3. **Token array.** Token IDs are bounds-checked against `n_vocab`; embd-only slots get a placeholder `0` [src/llama-batch.cpp:121-146]().
4. **Embedding array.** For mixed batches, rows are copied per-slot into a zeroed `n_tok*n_embd` buffer; otherwise the whole `embd` vector is copied [src/llama-batch.cpp:148-158]().
5. **Positions.** Stored section-major: `pos[j*n_tok + i]`. Token entries expand `[p]` to `[p,p,p,0]` for M-RoPE; embd entries use their `pos` as-is [src/llama-batch.cpp:184-196]().
6. **Sequence IDs.** Flattened into `seq_id_data`, with `n_seq_id[i]` and `seq_id[i]` pointers; each ID is checked against `n_seq_max` [src/llama-batch.cpp:202-220]().
7. **Output flags.** Copied from `tokens[i].output`. With `output_all`, a warning is emitted when some rows are not outputs.

Diagram: Validation Flow in Allocator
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

Sources: [src/llama-batch.cpp:28-220](), [src/llama-batch.h:13-15]()

---

## Splitting into `llama_ubatch`

After flattening, the allocator yields `llama_ubatch` micro-batches. The header declares three splitting strategies, with their parameters:

Diagram: Splitting Strategy Hierarchy
```mermaid
graph TD
    BA["llama_batch_allocr"]
    SS["split_simple"]
    SE["split_equal"]
    SQ["split_seq"]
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

`llama_ubatch` is intentionally lightweight: it holds raw pointers into either owned storage (`data`, a `std::shared_ptr<data_t>`) or external non-owning buffers [src/llama-batch.h:17-88]().

Diagram: Micro Batch Structure Code Entity Mapping
```mermaid
graph TB
subgraph CodeEntitySpace
    UB["llama_ubatch"]
    NT["n_tokens"]
    NST["n_seq_tokens"]
    NS["n_seqs"]
    NSU["n_seqs_unq"]
    NP["n_pos"]
    TK["token"]
    EM["embd"]
    ES["embd_state"]
    PS["pos"]
    NSI["n_seq_id"]
    SI["seq_id"]
    SIU["seq_id_unq"]
    SX["seq_idx"]
    OU["output"]
    TY["type"]
    DO["decision_order"]
    DP["data"]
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

- `is_mixed()` is true when `type` is non-null; `type[i]` is 0 for token rows and 1 for embd rows [src/llama-batch.h:33-35](). Consumers such as `ASSERT_EMBD_OR_TOKEN` reject mixed ubatches where only one kind is supported [src/llama-batch.h:91]().
- `is_pos_2d()` is true when `n_pos >= 3`, used for M-RoPE vision positions [src/llama-batch.h:27-30]().
- `equal_seqs()` reads `b_equal_seqs`, which marks uniform sequence layout [src/llama-batch.h:18-20]().
- `batch_idxs` in `data_t` maps each ubatch row back to its original batch index, used when returning outputs [src/llama-batch.h:79]().

Sources: [src/llama-batch.h:17-88]()

---

## Consumption in `llama_context`

`llama_context` owns a `llama_batch_allocr` (constructed with `n_pos_per_embd` and `allow_mixed` set when the architecture supports mixed batches and the context type is default) [src/llama-context.cpp:170-171](). The decode path:

Diagram: Decode Loop Execution Flow
```mermaid
sequenceDiagram
    participant User as "caller"
    participant Ctx as "llama_context::decode"
    participant Alloc as "balloc"
    participant Mem as "init_batch"
    participant MCtx as "llama_memory_context_i"
    participant PU as "process_ubatch"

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

`process_ubatch` applies the memory context, builds/reuses a graph, and computes the ubatch; it returns `nullptr` only on failure, with status in `ret` [src/llama-context.h:157-161]().

Sources: [src/llama-context.cpp:170-171](), [src/llama-context.h:157-168](), [src/llama-memory.h:120-123]()

---

## Mixed Rows in Graph Inputs

When a ubatch is mixed, `llm_graph_input_embd::set_input` gathers token ids and their slots into `mixed_tokens`/`mixed_slots`, copies embedding rows into `mixed_embd`, and fills `scale_rows` with `scale_tok` for token rows and `1.0` for embd rows [src/llama-graph.cpp:136-186](). `llm_graph_n_tok_rows` returns the number of token rows, used to size `mixed_tokens` for graph reuse [src/llama-graph.cpp:189-198]().

Sources: [src/llama-graph.cpp:132-198](), [src/llama-graph.h:133-153]()

---

## Continuous Batching and Parallel Decoding

- **Sequence tracking.** `seq_id_unq` and `seq_idx` identify unique sequence sets in a ubatch, enabling per-sequence pooled outputs and mapping sequences to KV streams [src/llama-batch.h:42-49]().
- **Dynamic sequence edits.** Memory-level operations (`seq_add`, `seq_rm`, `seq_cp`) let sequences grow, shrink, or fork between batches without re-initializing the context [src/llama-memory.h:141-146]().
- **Heterogeneous positions.** `n_pos` supports M-RoPE and 2D image positions in the same batch [src/llama-batch.h:27-30]().
- **Heterogeneous inputs.** Mixed ubatches allow tokens and embeddings (e.g., MTP hidden state through `state`/`embd_state`) to co-exist [src/llama-batch.h:52-54]().

Sources: [src/llama-batch.h:27-54](), [src/llama-batch.h:102-133](), [src/llama-memory.h:141-146]()

---

## Summary

The pipeline turns external `llama_batch_ext` inputs into validated, flattened arrays through `llama_batch_allocr::init`, splits them into `llama_ubatch` micro-batches via memory-driven strategies, and feeds them to `llama_context::process_ubatch` one at a time. Mixed token/embedding rows, multi-section positions, and per-sequence tracking let the same mechanism serve continuous batching, parallel decoding, and multimodal/MTP workloads.

Sources: [src/llama-batch.h:1-88](), [src/llama-batch.cpp:28-220](), [src/llama-context.h:157-168](), [src/llama-context.cpp:170-171](), [src/llama-graph.cpp:132-198](), [src/llama-memory.h:120-146]()

---

# Page: Memory Management and KV Cache

# Memory Management and KV Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-batch.cpp](src/llama-batch.cpp)
- [src/llama-batch.h](src/llama-batch.h)
- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-cparams.h](src/llama-cparams.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-kv-cache-dsv4.cpp](src/llama-kv-cache-dsv4.cpp)
- [src/llama-kv-cache-dsv4.h](src/llama-kv-cache-dsv4.h)
- [src/llama-kv-cache-iswa.cpp](src/llama-kv-cache-iswa.cpp)
- [src/llama-kv-cache-iswa.h](src/llama-kv-cache-iswa.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory-hybrid.cpp](src/llama-memory-hybrid.cpp)
- [src/llama-memory-hybrid.h](src/llama-memory-hybrid.h)
- [src/llama-memory-recurrent.cpp](src/llama-memory-recurrent.cpp)
- [src/llama-memory-recurrent.h](src/llama-memory-recurrent.h)
- [src/llama-memory.h](src/llama-memory.h)
- [tests/test-kv-cache.cpp](tests/test-kv-cache.cpp)

</details>



## Purpose and Scope

This page explains the memory management system in `llama.cpp`, focusing on key-value (KV) cache mechanisms, recurrent and hybrid memory models, Independent Sliding Window Attention (ISWA), DeepSeek V4 (DSV4) compressed caches, and state save/restore processes. This subsystem maintains all necessary model state across inference steps, such as attention keys/values, recurrent states, compressed caches, and supports complex batching workflows.

The scope includes:
- Abstract memory interface and main implementations (`llama_kv_cache` `[src/llama-kv-cache.h:20-20]`, `llama_memory_recurrent`, `llama_memory_hybrid`, and their variants).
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
    CHECK_VOCAB -->|"Yes"| RETURN_NULL
    CHECK_VOCAB -->|"No"| CHECK_RECURRENT
    CHECK_RECURRENT -->|"Yes"| CREATE_HYBRID
    CHECK_RECURRENT -->|"No"| CHECK_SWA
    CHECK_SWA -->|"No"| CREATE_KV
```
Sources: `[src/llama-memory.h:73-127]`, `[src/llama-kv-cache.h:20-109]`, `[src/llama-memory-hybrid.h:19-62]`

### Memory Type Summary

| Memory Type               | Source Files                      | Supported Architectures                     | Key Stored Tensors                         |
|---------------------------|---------------------------------|--------------------------------------------|-------------------------------------------|
| `llama_kv_cache`           | `[src/llama-kv-cache.cpp:1-120]()`  | Transformer-style models                    | `cache_k_l%d` (attention keys), `cache_v_l%d` (values) |
| `llama_memory_recurrent`   | `[src/llama-memory-recurrent.cpp:20-143]()` | Recurrent models (Mamba, RWKV, DeltaNet)   | `cache_r_l%d`, `cache_s_l%d` (recurrent states)        |
| `llama_memory_hybrid`      | `[src/llama-memory-hybrid.cpp:11-66]()`  | Hybrid models (Jamba, Griffin, Qwen3.5)    | Combines KV cache and recurrent memory    |

Sources: `[src/llama-memory.h:73-127]`, `[src/llama-kv-cache.h:20-109]`, `[src/llama-memory-hybrid.h:19-62]`, `[src/llama-memory-recurrent.cpp:20-139]`

---

## KV Cache Implementation

The `llama_kv_cache` class `[src/llama-kv-cache.h:20-200]()` implements the key-value cache used in transformer attention, managing multi-layer and multi-stream KV tensors with flexible features including offloading, unified caching, and variable-size embeddings.

### Structure and Components

- **Layers:** A vector of cache layer entries, each storing key (`k`) and value (`v`) `ggml_tensor *` pointers for a particular transformer layer.
- **Metadata Cells:** Shared pointer `v_cells_impl` referencing a vector of `llama_kv_cells` `[src/llama-kv-cells.h:76-122]()`, holding positional and sequence associations per KV cache cell.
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
- `state_write()` and `state_read()` are implemented across memory modules (`llama_kv_cache`, `llama_memory_recurrent`, `llama_memory_hybrid`) to serialize streams using `llama_io_write_i` and `llama_io_read_i` `[src/llama-kv-cache.h:151-154]()`.
- Supports partial and full saves with sequence filtering (`seq_id`, `flags`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CHECKPOINT["SessionCheckpointSaveState"]
        RESTORE["ResumeRestoreSession"]
    end

    subgraph "CodeEntitySpace"
        STATE_WRITE["llama_kv_cache::state_write [src/llama-kv-cache.h:153]"]
        STATE_READ["llama_kv_cache::state_read [src/llama-kv-cache.h:154]"]
        IO_WRITE["llama_io_write_i"]
        IO_READ["llama_io_read_i"]
    end

    CHECKPOINT -.-> STATE_WRITE
    RESTORE -.-> STATE_READ
    STATE_WRITE --> IO_WRITE
    STATE_READ --> IO_READ
```
Sources: `[src/llama-kv-cache.h:149-155]`, `[src/llama-memory.h:153-159]`, `[src/llama-memory-recurrent.cpp:20-143]`

---

## Memory Operations and Sequence Management

| Operation     | Description                                      | Implementation Code Pointer         |
|---------------|------------------------------------------------|------------------------------------|
| `seq_rm`      | Remove tokens from sequence in position range  | `[src/llama-kv-cache.cpp:1-120]()`       |
| `seq_cp`      | Copy partial state from one sequence to another| `[src/llama-kv-cache.cpp:1-120]()`       |
| `seq_keep`    | Retain only a sequence’s tokens                 | `[src/llama-kv-cache.cpp:1-120]()`       |
| `seq_add`     | Shift token positions by offset                  | `[src/llama-kv-cache.cpp:1-120]()`       |
| `seq_div`     | Divide token positions by integer                | `[src/llama-kv-cache.cpp:1-120]()`       |

Sources: `[src/llama-memory.h:104-160]`, `[src/llama-kv-cache.h:138-145]`

---

## Memory Breakdown and Monitoring

`memory_breakdown()` aggregates memory utilization by backend buffer type (`std::map<ggml_backend_buffer_type_t, size_t>`), enabling profiling of KV cache weights, recurrent buffers, and compute memory `[src/llama-memory.h:43-44]()`, `[src/llama-kv-cache.h:149-150]()`.

Sources: `[src/llama-memory.h:43-44]`, `[src/llama-kv-cache.h:149-150]`, `[src/llama-memory-recurrent.cpp:119-123]`

---

# Page: Computation Graph Building

# Computation Graph Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-batch.cpp](src/llama-batch.cpp)
- [src/llama-batch.h](src/llama-batch.h)
- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-cparams.h](src/llama-cparams.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory.h](src/llama-memory.h)
- [tests/test-kv-cache.cpp](tests/test-kv-cache.cpp)

</details>



## Purpose and Scope

This page explains how `llama.cpp` represents inference inputs as graph inputs, prepares attention-mask tensors (including KQ masks and row-based attention masks), verifies Hadamard transforms in computation graphs, manages Mixture-of-Experts (MoE) caching during graph construction, and checks whether input tensors and graphs can be reused. It focuses on the graph and batch interfaces in `src/llama-graph.h` and `src/llama-graph.cpp`, the MoE cache subsystem in `src/llama-moe-cache.h` and `src/llama-moe-cache.cpp`, plus the context entry points, Hadamard verification routines, and fused-operation identifiers visible in `src/llama-context.h` and `src/llama-context.cpp`. [src/llama-graph.h:42-57](), [src/llama-graph.h:107-205](), [src/llama-graph.cpp:33-132](), [src/llama-context.cpp:32-161]()

Sources: [src/llama-graph.h:42-57](), [src/llama-graph.h:107-205](), [src/llama-graph.cpp:33-132](), [src/llama-context.cpp:32-161]()

---

## Computational Graphs in GGML

Graph construction is exposed through graph-related types such as `ggml_cgraph`, `ggml_context`, and `ggml_tensor`. The graph input interface marks input tensors with `ggml_set_input()` where shown, and the graph-building code uses named tensor inputs such as `attn_inp_kq_mask` and `attn_inp_kv_rows`. [src/llama-graph.h:16-18](), [src/llama-graph.cpp:33-51](), [src/llama-graph.cpp:115-129]()

The graph interface distinguishes graph types for default, encoder, decoder, and decoder-MTP uses via `llm_graph_type`. A separate context-to-graph mapping function `ctx_type_to_graph_type()` maps `LLAMA_CONTEXT_TYPE_DEFAULT` to `LLM_GRAPH_TYPE_DEFAULT` and `LLAMA_CONTEXT_TYPE_MTP` to `LLM_GRAPH_TYPE_DECODER_MTP`. [src/llama-graph.h:42-47](), [src/llama-context.cpp:113-119]()

Sources: [src/llama-graph.h:16-18](), [src/llama-graph.h:42-47](), [src/llama-graph.cpp:33-51](), [src/llama-graph.cpp:115-129](), [src/llama-context.cpp:113-119]()

---

## Graph Lifecycle, Reuse Logic, and Hadamard Verification

`llama_context` exposes `process_ubatch()` to process a `llama_ubatch` with a selected `llm_graph_type` and an optional memory context. The declaration documents that the memory context, when provided, is applied first, and that the execution status is returned through a `ggml_status` reference. [src/llama-context.h:157-162]()

Graph-input reuse is handled at the input-object level. `llm_graph_input_i` declares `can_reuse()` and defaults to returning `false`; its comment explains that an input type should opt into reuse only after implementing the compatibility check. The embedding-input implementations compare relevant tensor dimensions against the incoming micro-batch. A separate KQ-mask check compares all four mask dimensions to the dimensions required by the new batch and KV-cache context. [src/llama-graph.h:107-130](), [src/llama-graph.cpp:53-70](), [src/llama-context.h:157-162]()

### Hadamard Graph Verification

Special architectures that fold weights with Hadamard transforms use `llama_verify_hadamard_graph()` to validate that each folded weight in the graph receives its forward Hadamard transform and each latent lookup receives its inverse transform. If a matmul consumes a Hadamard-folded weight without the activation transform or reads a latent table without an inverse transform, the verifier throws a runtime error. [src/llama-context.cpp:32-111]()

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

Sources: [src/llama-graph.h:107-130](), [src/llama-graph.cpp:53-70](), [src/llama-context.h:157-162](), [src/llama-context.cpp:32-111]()

---

## Graph Inputs Implementation

### Input Abstractions

`llm_graph_input_i` is the polymorphic base for graph inputs. Implementations must provide `set_input()`; they may override `can_reuse()` to report whether their currently stored tensors are compatible with new `llm_graph_params`. The default reuse result is `false`, which prevents reuse unless an input type supplies its own check. `LLAMA_GRAPH_INPUT_DEBUG` initializes the base class’s debug setting from environment variables. [src/llama-graph.h:107-130]()

Sources: [src/llama-graph.h:107-130]()

### Key Graph Input Classes

| Class | Input data and role |
|---|---|
| `llm_graph_input_embd` | Token IDs, embeddings, and mixed token/embedding inputs; includes optional per-row scale data and device embedding rows. [src/llama-graph.h:133-153]() |
| `llm_graph_input_embd_h` | Token IDs or embeddings plus a required hidden-state input `h`. [src/llama-graph.h:155-172]() |
| `llm_graph_input_batch_idxs` | Original batch index of each ubatch token, used as `set_rows` destination rows. [src/llama-graph.h:175-185]() |
| `llm_graph_input_pos` | Position tensor and position-layout metadata, including the number of positions per embedding and RoPE section order. [src/llama-graph.h:187-201]() |
| `llm_graph_input_attn_temp` | Temperature tuning inputs used by models like Llama 4. [src/llama-graph.h:203-205]() |

Sources: [src/llama-graph.h:133-205]()

### Embedding, Token, and Mixed Inputs

`llm_graph_input_embd::set_input()` copies token IDs into the `tokens` tensor when the micro-batch has tokens. For embedding row paths and non-mixed batches, it copies data into `embd_rows` or `embd`. For mixed batches, it requires the mixed-path tensors, collects token IDs and their batch slots, and copies token rows, slot indices, and embedding rows into their corresponding tensors. If `scale_rows` exists, the method writes one scale per input row, using `1.0` for embedding rows and `scale_tok` for token rows. [src/llama-graph.cpp:136-186]()

The class stores distinct tensor handles for `tokens`, `embd`, `mixed_tokens`, `mixed_slots`, `mixed_embd`, `scale_rows`, and `embd_rows`. The batch structure identifies mixed inputs with a per-row `type` array, where `0` means token and `1` means embedding. [src/llama-graph.h:133-153](), [src/llama-batch.h:33-35]()

Sources: [src/llama-graph.cpp:136-186](), [src/llama-graph.h:133-153](), [src/llama-batch.h:33-35]()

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

Sources: [src/llama-graph.h:133-185](), [src/llama-graph.cpp:136-186]()

---

## Attention Masking and KQ Masking

### Purpose

`build_attn_inp_kq_mask()` creates an input tensor named `attn_inp_kq_mask`. When fused KV rows are enabled, `build_attn_inp_attn_mask()` constructs both an `attn_inp_kv_rows` tensor (I32 `[n_kv_rows, n_slices]`) and an `attn_inp_kq_mask` tensor (F16 `[n_kv_rows, ubatch.n_tokens/n_slices, 1, n_slices]`). Otherwise, it builds a standard KQ mask over the entire cache. [src/llama-graph.cpp:33-51](), [src/llama-graph.cpp:105-132]()

Sources: [src/llama-graph.cpp:33-51](), [src/llama-graph.cpp:105-132]()

### Attention Mask Reuse Check

`can_reuse_attn_mask()` validates whether a previously built `llm_attn_mask` matches the layout required by the current ubatch and cparams. If fused KV rows are active, it checks `n_kv`, `n_kv_rows`, and slice dimensions; otherwise, it delegates to `can_reuse_kq_mask()`. [src/llama-graph.cpp:72-102]()

Sources: [src/llama-graph.cpp:72-102]()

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

Sources: [src/llama-graph.cpp:33-132]()

---

## MoE Cache and Graph Reuse

`llama_moe_cache` maintains recently and repeatedly used expert weights for host-resident Mixture-of-Experts (MoE) layers within device memory buffers [src/llama-context.h:10](), [src/llama-context.cpp:37-43](). During graph construction, expert lookup tensors and copies are integrated with Hadamard weight verification to ensure that cloned expert weights retain correct transformations. [src/llama-context.cpp:32-43]()

Sources: [src/llama-context.h:10](), [src/llama-context.cpp:32-43]()

---

## Fused Operations and Graph Probes

### Overview

`llm_fused_op` enumerates fused-operation categories used by the graph and context subsystems, including Flash Attention, Flash Attention over K/V rows, DeepSeek V4 hybrid cache operations (`LLM_FUSED_OP_DSV4_HC_PRE`, `LLM_FUSED_OP_DSV4_HC_COMB`, `LLM_FUSED_OP_DSV4_HC_POST`), and top-k mask operations. In `llama-context.cpp`, `llm_fused_op_probe` associates these fused-operation identifiers with human-readable names and token counts. [src/llama-graph.h:49-56](), [src/llama-context.cpp:121-161]()

Sources: [src/llama-graph.h:49-56](), [src/llama-context.cpp:121-161]()

---

## Summary

- `llama_ubatch` carries token, embedding, position, sequence, output, and optional hidden-state data into graph-input objects. [src/llama-batch.h:17-64]()
- `llm_graph_input_i` defines the input-setting and reuse-check interface; input types opt into reuse through their own compatibility checks. [src/llama-graph.h:107-130]()
- `llm_graph_input_embd`, `llm_graph_input_embd_h`, and `llm_graph_input_pos` transfer batch data into their graph tensors, including mixed inputs and position layouts. [src/llama-graph.h:133-201](), [src/llama-graph.cpp:136-186]()
- `llama_verify_hadamard_graph()` ensures that Hadamard-folded weights and latent lookups are correctly paired with forward and inverse transforms. [src/llama-context.cpp:32-111]()
- `build_attn_inp_attn_mask()` creates named, typed attention mask inputs (`attn_inp_kq_mask` and `attn_inp_kv_rows`), and `can_reuse_attn_mask()` verifies their dimensions. [src/llama-graph.cpp:72-132]()
- `llm_fused_op` and `llm_fused_op_probe` track hardware acceleration probes such as Flash Attention and DeepSeek V4 hybrid cache ops. [src/llama-graph.h:49-56](), [src/llama-context.cpp:121-161]()
- `llama_context::process_ubatch()` serves as the context-level entry point for processing micro-batches with specific graph types. [src/llama-context.h:157-162]()

Sources: [src/llama-batch.h:17-64](), [src/llama-graph.h:49-201](), [src/llama-graph.cpp:72-186](), [src/llama-context.h:157-162](), [src/llama-context.cpp:32-161]()

---

# Page: Token Sampling and Generation

# Token Sampling and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/run.sh](ci/run.sh)
- [common/reasoning-budget.cpp](common/reasoning-budget.cpp)
- [common/reasoning-budget.h](common/reasoning-budget.h)
- [common/sampling.cpp](common/sampling.cpp)
- [common/sampling.h](common/sampling.h)
- [src/llama-sampler.cpp](src/llama-sampler.cpp)
- [src/llama-sampler.h](src/llama-sampler.h)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test-backend-sampler.cpp](tests/test-backend-sampler.cpp)
- [tests/test-reasoning-budget.cpp](tests/test-reasoning-budget.cpp)
- [tests/test-sampling.cpp](tests/test-sampling.cpp)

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

- [common/chat-auto-parser-generator.cpp](common/chat-auto-parser-generator.cpp)
- [common/chat-auto-parser-helpers.cpp](common/chat-auto-parser-helpers.cpp)
- [common/chat-auto-parser.h](common/chat-auto-parser.h)
- [common/chat-diff-analyzer.cpp](common/chat-diff-analyzer.cpp)
- [common/chat-peg-parser.cpp](common/chat-peg-parser.cpp)
- [common/chat-peg-parser.h](common/chat-peg-parser.h)
- [common/chat.cpp](common/chat.cpp)
- [common/chat.h](common/chat.h)
- [common/jinja/caps.cpp](common/jinja/caps.cpp)
- [common/jinja/caps.h](common/jinja/caps.h)
- [common/jinja/lexer.cpp](common/jinja/lexer.cpp)
- [common/jinja/lexer.h](common/jinja/lexer.h)
- [common/jinja/parser.cpp](common/jinja/parser.cpp)
- [common/jinja/runtime.cpp](common/jinja/runtime.cpp)
- [common/jinja/runtime.h](common/jinja/runtime.h)
- [common/jinja/string.cpp](common/jinja/string.cpp)
- [common/jinja/string.h](common/jinja/string.h)
- [common/jinja/utils.h](common/jinja/utils.h)
- [common/jinja/value.cpp](common/jinja/value.cpp)
- [common/jinja/value.h](common/jinja/value.h)
- [common/json-schema.h](common/json-schema.h)
- [common/parsers/cohere2moe.cpp](common/parsers/cohere2moe.cpp)
- [common/parsers/deepseek.cpp](common/parsers/deepseek.cpp)
- [common/parsers/functionary-v3-2.cpp](common/parsers/functionary-v3-2.cpp)
- [common/parsers/gemma4.cpp](common/parsers/gemma4.cpp)
- [common/parsers/gigachat-v3.cpp](common/parsers/gigachat-v3.cpp)
- [common/parsers/gpt-oss.cpp](common/parsers/gpt-oss.cpp)
- [common/parsers/kimi-k2.cpp](common/parsers/kimi-k2.cpp)
- [common/parsers/kimi-k3.cpp](common/parsers/kimi-k3.cpp)
- [common/parsers/lfm2.cpp](common/parsers/lfm2.cpp)
- [common/parsers/minicpm5.cpp](common/parsers/minicpm5.cpp)
- [common/parsers/minimax-m3.cpp](common/parsers/minimax-m3.cpp)
- [common/parsers/ministral3.cpp](common/parsers/ministral3.cpp)
- [common/parsers/muse-glimmer.cpp](common/parsers/muse-glimmer.cpp)
- [common/parsers/qwen3-coder.cpp](common/parsers/qwen3-coder.cpp)
- [common/peg-parser.cpp](common/peg-parser.cpp)
- [common/peg-parser.h](common/peg-parser.h)
- [models/templates/poolside-Laguna-S-2.1.jinja](models/templates/poolside-Laguna-S-2.1.jinja)
- [src/llama-chat.cpp](src/llama-chat.cpp)
- [src/llama-chat.h](src/llama-chat.h)
- [tests/peg-parser/test-basic.cpp](tests/peg-parser/test-basic.cpp)
- [tests/peg-parser/test-gbnf-generation.cpp](tests/peg-parser/test-gbnf-generation.cpp)
- [tests/peg-parser/test-json-parser.cpp](tests/peg-parser/test-json-parser.cpp)
- [tests/peg-parser/test-python-dict-parser.cpp](tests/peg-parser/test-python-dict-parser.cpp)
- [tests/peg-parser/test-unicode.cpp](tests/peg-parser/test-unicode.cpp)
- [tests/test-chat-auto-parser.cpp](tests/test-chat-auto-parser.cpp)
- [tests/test-chat-peg-parser.cpp](tests/test-chat-peg-parser.cpp)
- [tests/test-chat-template.cpp](tests/test-chat-template.cpp)
- [tests/test-chat.cpp](tests/test-chat.cpp)
- [tests/test-jinja.cpp](tests/test-jinja.cpp)

</details>



## Purpose and Scope

This document details the chat template system in `llama.cpp`, which transforms structured conversational data—comprising a sequence of messages with roles such as `system`, `user`, and `assistant`—into model-specific prompt formats. This system integrates a customized, high-performance Jinja2-compatible engine (dubbed `minja`), automated differential analysis with generated Parsing Expression Grammar (PEG) parsers, and advanced support for tool/function calls and reasoning extraction from message content.

For related details, refer to the [Tokenization and Vocabulary (3.3)](3.3) page for tokenization of prompt text, and [Token Sampling and Generation (3.8)](3.8) for response generation techniques.

Sources: `[common/chat.h:1-12]`, `[src/llama-chat.h:1-75]`

---

## Overview

The chat template system in `llama.cpp` orchestrates the following:

- **Natural Language Conversation**: A structured sequence of messages represented by the `common_chat_msg` structure, including roles and optional tool calls `[common/chat.h:89-139]`.
- **Template-Based Prompt Formatting**: Rendering messages into prompt strings using high-performance Jinja2-style templates stored in `models/templates/`.
- **Automatic Parser Generation**: Using template differential analysis to produce PEG parsers that reliably extract structured message components from model output `[common/chat-auto-parser-generator.cpp:23-29]`.
- **Tool Calling Enablement**: Parsing and validating embedded tool/function-call invocations tightly integrated with JSON schema-based grammars `[common/chat-auto-parser-generator.cpp:66-93]`.
- **Reasoning and Thought Extraction**: Support for messages containing specialized reasoning or "inner thought" segments `[common/chat-auto-parser-generator.cpp:104-106]`.

### Key Components

- **Jinja2-like Template Engine (`minja`)**: Custom lightweight implementation for chat template rendering with runtime variables and advanced features `[common/chat.h:59-87]`.
- **Template Detection and Selection**: Heuristics identify common chat prompt template types (e.g., ChatML, Llama2, Mistral) for proper usage `[src/llama-chat.cpp:89-142]`.
- **Autoparser**: Conducts differential template inspection, generating PEG parsers for content, tool calls, and reasoning segments `[common/chat-auto-parser-generator.cpp:23-96]`.
- **PEG Parser and Grammar Builder**: Builds Parsing Expression Grammar-based parsers and assists with GBNF grammar formation based on JSON schemas to handle tool calls `[common/chat-peg-parser.cpp:196-197]`.
- **Message Structures**: `common_chat_msg` holds decoded messages with hierarchy for content parts, reasoning, and tool calls `[common/chat.h:89-139]`.

Sources: `[common/chat.h:1-12]`, `[src/llama-chat.cpp:28-83]`, `[common/chat-auto-parser-generator.cpp:23-97]`

---

## System Architecture

The system acts as a direct bridge from **Natural Language Space** (structured chat messages and tool declarations) to **Code Entity Space** (templates, parsers, grammars, and arenas):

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
Sources: `[common/chat.h:27-128]`, `[common/chat-auto-parser-generator.cpp:23-65]`, `[common/chat.cpp:37-114]`

---

## The Jinja2 Engine (`minja`)

The custom Jinja2-compatible template engine, implemented under `common/jinja/`, is a critical foundation for chat prompt formatting.

### Core Concepts and Entities

| Entity                  | Role and Description                                                                                  | Source Location          |
|-------------------------|-----------------------------------------------------------------------------------------------------|--------------------------|
| `jinja::lexer`          | Tokenizes Jinja template source strings into tokens                                                 | `[common/jinja/lexer.cpp:1-160]` |
| `jinja::program`        | Compiled parsed template ready for rendering                                                        | `[common/chat.h:59-87]`   |
| `jinja::caps`           | Capability flags describing template feature support                                                | `[common/chat.h:64-64]`   |
| `jinja::value`          | Variant data type holding runtime template variables (string, array, object, boolean, etc.)         | `[common/jinja/value.cpp:1-219]` |

### Template Detection

`llm_chat_detect_template` uses heuristics to classify raw template strings into known chat template types by searching for well-known tokens or patterns:

| Template                      | Marker Example                       | Reference Location             |
|-------------------------------|-----------------------------------|-------------------------------|
| `LLM_CHAT_TEMPLATE_CHATML`    | `<|im_start|>`                   | `[src/llama-chat.cpp:99-104]` |
| `LLM_CHAT_TEMPLATE_LLAMA_2`   | `<<SYS>>`                        | `[src/llama-chat.cpp:127-139]`|
| `LLM_CHAT_TEMPLATE_MISTRAL_V3`| `[AVAILABLE_TOOLS]`              | `[src/llama-chat.cpp:111-121]`|
| `LLM_CHAT_TEMPLATE_PHI_3`     | `<|assistant|>` + `<|end|>`      | `[src/llama-chat.cpp:140-141]`|
| Multiple specialized templates (Granite, DeepSeek, Bailing2, etc.) | Various markers | `[src/llama-chat.cpp:28-150]` |

Sources: `[common/chat.h:52-79]`, `[src/llama-chat.cpp:28-150]`, `[common/jinja/value.cpp:1-219]`

---

## Message Structure and Parsing

### `common_chat_msg`

The core structure representing a single chat message has the following schema:

| Field             | Description                                                    | Source                         |
|-------------------|----------------------------------------------------------------|--------------------------------|
| `role`            | Actor role in chat: `"system"`, `"user"`, `"assistant"`, `"tool"`, etc. | `[common/chat.h:89-91]`        |
| `content`         | Plain text content string                                      | `[common/chat.h:91]`           |
| `content_parts`   | Segmented content parts supporting text/media (e.g., markers)  | `[common/chat.h:92]`           |
| `tool_calls`       | Vector of embedded tool call invocations in the message        | `[common/chat.h:93-94]`        |
| `reasoning_content`| Optional reasoning or intermediate thought content field       | `[common/chat.h:94]`           |
| `tool_name`, `tool_call_id` | Metadata fields for tool invocation tracking            | `[common/chat.h:95-96]`        |

`common_chat_msg` provides utilities like `render_content()` for serializing parts into string, and JSON export compatible with the OpenAI message format `[common/chat.cpp:77-95]`.

Sources: `[common/chat.h:89-139]`, `[common/chat.cpp:77-95]`

### Autoparser Overview

The `autoparser` namespace hosts functionality to analyze chat templates via differential analysis and generate appropriate PEG parsers that decompose model output strings back into structured `common_chat_msg` instances.

#### Workflow Steps

- **Analyze Template**  
  Runs differential analysis on various sample prompt renderings to identify delimiters, content wrappers, tool call sections, and reasoning slots `[common/chat-auto-parser-generator.cpp:23-29]`.
  
- **Generate PEG Parser**  
  Builds parsers covering message roles, content, reasoning, and tool call markup using `common_chat_peg_builder` `[common/chat-auto-parser-generator.cpp:31-65]`.
  
- **Optional Grammar Compilation**  
  Generates grammar for tool call parsing if JSON schemas for tools exist, supporting constraints on emitted output `[common/chat-auto-parser-generator.cpp:66-93]`.
  
- **Parsing Output**  
  Uses compiled PEG parsers (constructed by `build_chat_peg_parser`) to extract structured messages including nested tool calls `[common/chat-peg-parser.cpp:190-197]`.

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
Sources: `[common/chat-auto-parser-generator.cpp:23-97]`, `[common/chat-peg-parser.cpp:190-197]`, `[common/chat.h:80-130]`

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

This grammar is integrated with the PEG parser during output parsing to validate tool calls seamlessly `[common/chat-auto-parser-generator.cpp:66-94]`.

Sources: `[common/chat-auto-parser-generator.cpp:16-112]`, `[common/chat-peg-parser.cpp:157-182]`, `[common/chat.h:27-35]`

---

## Special Handling for Reasoning Content

Certain chat models emit specialized "reasoning content" representing internal deliberation or chain-of-thought segments distinct from the main content.

### Reasoning Modes

- **Tag-Based Reasoning**: Reasoning surrounded by specific tags (e.g., `<think>`)
- **Delimited Reasoning**: Using start/end delimiters without explicit tags
- **No Reasoning**: Plain content only

The autoparser detects and builds PEG parsers that extract reasoning content appropriately, storing it in the `reasoning_content` field of the parsed message `[common/chat-auto-parser-generator.cpp:104-111]`.

### Template-Specific Patches and Workarounds

Several templates require special patching in the autoparser to accommodate legacy or non-standard formatting:

- Old Qwen and DeepSeek templates use specific `<think>` tags but lack explicit reasoning content support.
- Granite template utilizes separate `<think>` and `<response>` sections.
- Cohere Command R+ wraps content in special tokens.
- Functionary uses function tags like `<function=...>` without section delimiters.

Sources: `[common/chat-auto-parser-generator.cpp:138-150]`, `[common/chat.h:85]`

---

## Usage and Testing

Testing and validation of chat templates and parsers is conducted through several dedicated test utilities:

| Test Utility          | Purpose                                          | Source                       |
|-----------------------|-------------------------------------------------|------------------------------|
| `test-chat`           | Tests chat parsing, grammar generation, tool calling across templates | `[tests/test-chat.cpp:1-150]`       |
| `test-jinja`          | Validates the `minja` Jinja engine              | `[tests/test-jinja.cpp:16-89]`      |
| `test-chat-template`  | CLI tool rendering chat templates with JSON input, checking output behavior | `[tests/test-chat.cpp:150-170]` |

These tests cover core functional correctness, tool invocation parsing, and template rendering robustness.

Sources: `[tests/test-chat.cpp:1-150]`, `[tests/test-jinja.cpp:16-89]`

---

## Summary Flow Diagram: Chat Templates to Parsed Messages and Tools

Diagram: End-to-End Chat Pipeline Mapping Natural Language Space to Code Entity Space
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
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
Sources: `[common/chat.h:51-130]`, `[common/chat-auto-parser-generator.cpp:16-135]`, `[common/chat-peg-parser.h:1-80]`

---

# Page: Adapters and Fine-tuning

# Adapters and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convert_lora_to_gguf.py](convert_lora_to_gguf.py)
- [examples/convert_legacy_llama.py](examples/convert_legacy_llama.py)
- [gguf-py/gguf/__init__.py](gguf-py/gguf/__init__.py)
- [gguf-py/gguf/lazy.py](gguf-py/gguf/lazy.py)
- [gguf-py/gguf/metadata.py](gguf-py/gguf/metadata.py)
- [gguf-py/gguf/quants.py](gguf-py/gguf/quants.py)
- [gguf-py/gguf/utility.py](gguf-py/gguf/utility.py)
- [gguf-py/tests/test_metadata.py](gguf-py/tests/test_metadata.py)
- [gguf-py/tests/test_quants.py](gguf-py/tests/test_quants.py)
- [include/llama-cpp.h](include/llama-cpp.h)
- [src/llama-adapter.cpp](src/llama-adapter.cpp)
- [src/llama-adapter.h](src/llama-adapter.h)

</details>



## Purpose and Scope

This page details the adapter and fine-tuning subsystems implemented in `llama.cpp`, covering LoRA (Low-Rank Adaptation) adapters, control vectors (activation engineering), GGUF adapter conversion tools, metadata parsing, and resource management.

Sources: [src/llama-adapter.h:17-88](), [src/llama-adapter.cpp:16-206](), [convert_lora_to_gguf.py:1-194]()

---

## LoRA (Low-Rank Adaptation)

LoRA adapters approximate full-parameter weight updates by decomposing weight matrices into low-rank multiplier pairs, $A$ and $B$. In `llama.cpp`, adapter parameters are serialized into GGUF files, loaded into memory, and dynamically applied to corresponding base-model tensors during inference graph evaluation.

### Implementation Details: `llama_adapter_lora` and `llama_adapter_lora_weight`

The runtime representation of an adapter is managed by `llama_adapter_lora`, which tracks backend buffers, GGUF metadata, and a hash map (`ab_map`) linking base tensor names to low-rank weights. Each low-rank set is wrapped in a `llama_adapter_lora_weight` struct containing the two factor tensors.

| Structure or Class | File Path & Role |
|---|---|
| `llama_adapter_lora` | [src/llama-adapter.h:63-88]() — Container for adapter state, `ab_map`, active contexts, buffers, and scaling configurations. |
| `llama_adapter_lora_weight` | [src/llama-adapter.h:48-61]() — Holds pointers to the low-rank factor tensors `a` and `b`, providing scale calculation routines. |
| `ab_map` | [src/llama-adapter.h:63-67]() — `std::unordered_map` mapping base model tensor names to `llama_adapter_lora_weight` entries. |

The effective LoRA scaling factor is calculated dynamically using the adapter scale, rank $r$, and scaling parameter $\alpha$:
$$\text{scale} = \alpha \neq 0 ? \text{adapter\_scale} \times \alpha / r : \text{adapter\_scale}$$

Sources: [src/llama-adapter.h:48-88]()

### Data Flow: Loading and Applying LoRA Adapters

Initialization starts via `llama_adapter_lora_init_impl()`, which parses the GGUF container, validates metadata constraints, and populates `ab_map`. During inference, `llama_adapter_lora::get_weight()` queries `ab_map` for active layers to inject low-rank updates.

**Diagram: LoRA GGUF Loading to Code Entity Mapping**

```mermaid
flowchart TD
    GGF["GGUFAdapterFile"] --> Init["llama_adapter_lora_init_impl"]
    Init --> Validate["Validate Metadata & Architecture"]
    Validate --> Load["Load LoRA Tensors"]
    Load --> Map["Populate ab_map"]
    Map --> Adapter["llama_adapter_lora"]
    Adapter --> Weight["llama_adapter_lora_weight"]
    Weight --> Lookup["llama_adapter_lora::get_weight"]
    Lookup --> Inference["Apply Scaled Low-Rank Matrix Multiply"]
```

Sources: [src/llama-adapter.cpp:140-206](), [src/llama-adapter.h:48-88]()

---

### Conversion Pipeline: `convert_lora_to_gguf.py`

The Python conversion utility transforms HuggingFace or raw PyTorch LoRA checkpoints into GGUF format. It utilizes `LoraTorchTensor` to intercept slicing, reshaping, and transposition operations on decoupled $A$ and $B$ tensors.

| Component / Function | Role |
|---|---|
| `convert_lora_to_gguf.py` | [convert_lora_to_gguf.py:1-194]() — Entry point script orchestrating configuration loading and weight conversion. |
| `LoraTorchTensor` | [convert_lora_to_gguf.py:40-194]() — Wrapper facilitating shape modifications, rank tracking, and tensor splitting for factorized weights. |
| `SafetensorRemote` | [gguf-py/gguf/utility.py:93-153]() — Utility class for streaming remote safetensor weights during conversion. |

**Diagram: Python Conversion Pipeline Entity Mapping**

```mermaid
flowchart LR
    subgraph PythonConversionSpace["Python Conversion Space"]
        Script["convert_lora_to_gguf.py"]
        TensorWrapper["LoraTorchTensor"]
        RemoteLoader["SafetensorRemote"]
    end
    subgraph Output["Target Format"]
        GGUFWriter["gguf.GGUFWriter"]
    end
    RemoteLoader -.-> TensorWrapper
    Script --> TensorWrapper
    TensorWrapper --> GGUFWriter
```

Sources: [convert_lora_to_gguf.py:1-194](), [gguf-py/gguf/utility.py:93-153]()

---

## Control Vectors (Activation Engineering)

Control vectors modify hidden state activations directly during forward execution rather than altering model weights.

### Implementation: `llama_adapter_cvec`

Managed by `llama_adapter_cvec`, control vectors allocate per-layer F32 directional tensors that are added directly to the hidden states via `ggml_add`. Layer 0 is deliberately skipped as control vectors apply to transformer layer outputs.

| Member Function | Role |
|---|---|
| `llama_adapter_cvec::init()` | [src/llama-adapter.cpp:33-94]() — Allocates GGML contexts, backend buffers, and 1D F32 tensors for each layer. |
| `llama_adapter_cvec::apply()` | [src/llama-adapter.cpp:96-136]() — Copies external control vector data into target layer tensors. |
| `llama_adapter_cvec::apply_to()` | [src/llama-adapter.cpp:24-31]() — Injects the vector into the target computation graph node using `ggml_add`. |
| `llama_adapter_cvec::tensor_for()` | [src/llama-adapter.cpp:16-22]() — Retrieves the F32 tensor for a specific layer index `il`. |

**Diagram: Control-Vector Runtime Code Entity Interactions**

```mermaid
flowchart LR
    subgraph RuntimeSpace["llama_adapter_cvec Runtime Space"]
        Init["llama_adapter_cvec::init"]
        Apply["llama_adapter_cvec::apply"]
        GetTensor["llama_adapter_cvec::tensor_for"]
        ApplyTo["llama_adapter_cvec::apply_to"]
    end
    subgraph GGMLSpace["GGML Computation Space"]
        AddOp["ggml_add"]
    end
    Init --> Apply
    Apply --> GetTensor
    GetTensor --> ApplyTo
    ApplyTo --> AddOp
```

Sources: [src/llama-adapter.cpp:16-136](), [src/llama-adapter.h:17-40]()

---

## Memory and Lifecycle Management

Resource cleanup for adapters relies on C++ smart pointer wrappers defined in the core helper headers. `llama_adapter_lora_ptr` wraps `llama_adapter_lora` objects using a custom deleter structure (`llama_adapter_lora_deleter`) to ensure safe memory release.

Sources: [include/llama-cpp.h:23-34](), [src/llama-adapter.h:36-40](), [src/llama-adapter.h:69-70]()

---

## Metadata and Utilities

Adapter GGUF files contain specific key-value metadata to verify compatibility with target base models.

### Common Adapter Metadata Keys

| Key | Description |
|---|---|
| `general.type` | Set to `"adapter"` to designate the file structure. [src/llama-adapter.cpp:150-206]() |
| `adapter.type` | Specifies the subtype, such as `"lora"` or `"cvec"`. [src/llama-adapter.cpp:150-206]() |
| `general.architecture` | Matches the target model architecture registry identifier. [src/llama-adapter.cpp:150-206]() |

Additional utility functions handle metadata overrides, naming conventions, and quantization schemas.

Sources: [src/llama-adapter.cpp:150-206](), [gguf-py/gguf/metadata.py:19-120](), [gguf-py/gguf/utility.py:55-153](), [gguf-py/gguf/quants.py:57-77]()

---

## References

- LoRA Adapter Implementation: [src/llama-adapter.h:48-88](), [src/llama-adapter.cpp:140-206]()
- Control Vector Implementation: [src/llama-adapter.h:17-40](), [src/llama-adapter.cpp:16-136]()
- LoRA Conversion Script: [convert_lora_to_gguf.py:1-194]()
- Metadata & Utilities: [gguf-py/gguf/metadata.py:19-120](), [gguf-py/gguf/utility.py:55-153]()
- Smart Pointer Wrappers: [include/llama-cpp.h:23-34]()

Sources: [src/llama-adapter.h:17-88](), [src/llama-adapter.cpp:16-206](), [convert_lora_to_gguf.py:1-194](), [include/llama-cpp.h:23-34]()

---

# Page: Supported Model Architectures

# Supported Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conversion/bailingmoe.py](conversion/bailingmoe.py)
- [conversion/chatglm.py](conversion/chatglm.py)
- [conversion/deci.py](conversion/deci.py)
- [conversion/exaone.py](conversion/exaone.py)
- [conversion/gemma.py](conversion/gemma.py)
- [conversion/glm.py](conversion/glm.py)
- [conversion/kimi_k3.py](conversion/kimi_k3.py)
- [conversion/llama.py](conversion/llama.py)
- [conversion/mimo.py](conversion/mimo.py)
- [conversion/minicpm.py](conversion/minicpm.py)
- [docs/build-profiling.md](docs/build-profiling.md)
- [scripts/build-profile.ps1](scripts/build-profile.ps1)
- [scripts/build-profile.sh](scripts/build-profile.sh)
- [src/llama-memory-hybrid-idx.cpp](src/llama-memory-hybrid-idx.cpp)
- [src/llama-memory-hybrid-idx.h](src/llama-memory-hybrid-idx.h)
- [src/models/cohere2moe.cpp](src/models/cohere2moe.cpp)
- [src/models/deepseek32.cpp](src/models/deepseek32.cpp)
- [src/models/deepseek4.cpp](src/models/deepseek4.cpp)
- [src/models/deepseek41.cpp](src/models/deepseek41.cpp)
- [src/models/delta-net-base.cpp](src/models/delta-net-base.cpp)
- [src/models/dots3note.cpp](src/models/dots3note.cpp)
- [src/models/gemma3n.cpp](src/models/gemma3n.cpp)
- [src/models/gemma4-assistant.cpp](src/models/gemma4-assistant.cpp)
- [src/models/gemma4.cpp](src/models/gemma4.cpp)
- [src/models/glm-dsa.cpp](src/models/glm-dsa.cpp)
- [src/models/glm4-moe.cpp](src/models/glm4-moe.cpp)
- [src/models/glm5-next.cpp](src/models/glm5-next.cpp)
- [src/models/granite-hybrid.cpp](src/models/granite-hybrid.cpp)
- [src/models/granite-swa.cpp](src/models/granite-swa.cpp)
- [src/models/granite-switch.cpp](src/models/granite-switch.cpp)
- [src/models/granite.cpp](src/models/granite.cpp)
- [src/models/hy-v3.cpp](src/models/hy-v3.cpp)
- [src/models/hy-v4.cpp](src/models/hy-v4.cpp)
- [src/models/jais2.cpp](src/models/jais2.cpp)
- [src/models/kimi-linear.cpp](src/models/kimi-linear.cpp)
- [src/models/llama.cpp](src/models/llama.cpp)
- [src/models/minimax-m3.cpp](src/models/minimax-m3.cpp)
- [src/models/mistral-large4.cpp](src/models/mistral-large4.cpp)
- [src/models/mistral3.cpp](src/models/mistral3.cpp)
- [src/models/nemotron-h-moe.cpp](src/models/nemotron-h-moe.cpp)
- [src/models/nemotron-h.cpp](src/models/nemotron-h.cpp)
- [src/models/qwen3.cpp](src/models/qwen3.cpp)
- [src/models/qwen35.cpp](src/models/qwen35.cpp)
- [src/models/qwen35moe.cpp](src/models/qwen35moe.cpp)
- [src/models/qwen3moe.cpp](src/models/qwen3moe.cpp)
- [src/models/qwen3next.cpp](src/models/qwen3next.cpp)
- [src/models/qwen4exp.cpp](src/models/qwen4exp.cpp)
- [src/models/step35.cpp](src/models/step35.cpp)

</details>



The purpose and scope of this page is to detail the 100+ model architectures supported by `llama.cpp` implemented in `src/models/` (including dense transformers, Mamba/RWKV recurrent models, hybrid linear attention, MoE models, diffusion LLMs, and speculative prediction heads), along with their corresponding per-architecture Python conversion modules in `conversion/`.

---

## Architecture Registry and Discovery

Supported architectures are enumerated in the `llm_arch` enum (defined in `src/llama-arch.h`, not shown here). The string identifiers for these architectures are embedded in GGUF metadata as `general.architecture`. During model instantiation, `llama_model_loader` reads this metadata string, resolves the matching enum, and invokes the corresponding architecture subclass in C++ (e.g., `llama_model_deepseek4`, `llama_model_qwen35`, or `llama_model_minimax_m3`) [src/models/deepseek4.cpp:11-72](), [src/models/qwen35.cpp:4-31](), [src/models/minimax-m3.cpp:13-39]().

### Mapping Model Names to C++ Classes

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_DS4["DeepSeek-V4 Model"]
        NL_Q35["Qwen3.5 Model"]
        NL_MM3["MiniMax-M3 Model"]
    end

    subgraph "CodeEntitySpace"
        ARCH_ENUM["llm_arch Enum\n(src/llama-arch.h)"]
        CLS_DS4["llama_model_deepseek4\n(src/models/deepseek4.cpp:11)"]
        CLS_Q35["llama_model_qwen35\n(src/models/qwen35.cpp:4)"]
        CLS_MM3["llama_model_minimax_m3\n(src/models/minimax-m3.cpp:13)"]
    end

    NL_DS4 --> ARCH_ENUM
    NL_Q35 --> ARCH_ENUM
    NL_MM3 --> ARCH_ENUM

    ARCH_ENUM --> CLS_DS4
    ARCH_ENUM --> CLS_Q35
    ARCH_ENUM --> CLS_MM3
```

Sources: [src/models/deepseek4.cpp:11-72](), [src/models/qwen35.cpp:4-31](), [src/models/minimax-m3.cpp:13-39]()

---

## Advanced Transformer, MLA, and Hyper-Connection Variants

Modern foundation models introduce complex architectural topologies that extend beyond standard Transformer decoders. These include Multi-head Latent Attention (MLA), Hyper-Connections (mHC), sparse indexers, decision routing blocks, and Multi-Token Prediction (MTP) heads.

- **DeepSeek-V4:** Implemented in `src/models/deepseek4.cpp`, utilizing hyper-connection streams (`dsv4_hc_mult`), Sinkhorn iterations for routing normalization (`dsv4_hc_sinkhorn_iters`), Query-Sparse Attention (QSA) indexers, and SWA support [src/models/deepseek4.cpp:20-66]().
- **Qwen3.5 / Qwen3.5 MoE / Qwen4-Exp:** Implemented in `src/models/qwen35.cpp`, `src/models/qwen35moe.cpp`, and `src/models/qwen4exp.cpp`, featuring hybrid linear attention layers (gated delta net), auxiliary MTP blocks, and n-gram hash embeddings [src/models/qwen4exp.cpp:26-127](), [src/models/qwen35.cpp:4-31](), [src/models/qwen35moe.cpp:4-34]().
- **MiniMax-M3 & GLM-DSA / GLM5-Next:** Implemented in `src/models/minimax-m3.cpp`, `src/models/glm-dsa.cpp`, and `src/models/glm5-next.cpp`, providing sparse attention (MSA/DSA), leading-dense layers, and mHC residual streams [src/models/minimax-m3.cpp:13-39](), [src/models/glm-dsa.cpp:29-72](), [src/models/glm5-next.cpp:7-59]().

```mermaid
graph LR
    Input["Input Tokens"]
    +--> MLA["Multi-Head Latent Attention\n(layer.wq_a / layer.wkv)"]
    +--> HC["Hyper-Connection Mixing\n(layer.hc_attn_fn)"]
    +--> MoE["Routed/Shared MoE Experts\n(layer.ffn_gate_inp)"]
    +--> Indexer["Sparse Attention Indexer\n(indexer_top_k)"]
    +--> Output["Layer Output"]
```

Sources: [src/models/deepseek4.cpp:20-72](), [src/models/glm5-next.cpp:7-59](), [src/models/minimax-m3.cpp:13-39]()

---

## Recurrent, Linear, and Hybrid Architectures (Mamba/RWKV, Gated Delta Net)

Recurrent architectures utilize state-space models (SSMs) or linear attention to reduce inference complexity from quadratic to linear in sequence length by maintaining recurrent state tensors (`conv_states_all`, `ssm_states_all`) [src/models/delta-net-base.cpp:53-77]().

### Gated Delta Networks and Chunking

Models like Qwen3.5, Qwen4-Exp, and GLM5-Next incorporate linear attention layers (Gated Delta Net). The class `llm_build_delta_net_base` implemented in `src/models/delta-net-base.cpp` provides chunked matrix solvers and state transition helpers (`build_delta_net`, `build_conv_state`, `build_recurrent_attn`) to compute sequence transformations efficiently [src/models/delta-net-base.cpp:8-51](), [src/models/qwen35.cpp:70-97](), [src/models/glm5-next.cpp:98-120]().

```mermaid
graph TD
    InputTokens["Input Token Embeddings"]
    Conv1D["1D Convolution\n(layer.ssm_conv1d / build_conv_state)"]
    DeltaNet["Gated Delta Net\n(ggml_gated_delta_net / build_delta_net)"]
    StateMem["Recurrent State Memory\n(ssm_states_all)"]
    LayerOutput["Layer Output"]

    InputTokens --> Conv1D --> DeltaNet --> StateMem --> LayerOutput
```

Sources: [src/models/delta-net-base.cpp:8-152](), [src/models/qwen35.cpp:70-97](), [src/models/glm5-next.cpp:98-120]()

---

## Mixture-of-Experts (MoE) Models and Routing

MoE architectures scale model parameter capacity by routing tokens through a subset of expert FFN blocks per layer.

### MoE Components and Routing Logic

- **Routed Experts:** Selected via gating tensors like `layer.ffn_gate_inp` and expert weight stacks (`layer.ffn_down_exps`, `layer.ffn_gate_exps`) [src/models/qwen35moe.cpp:95-97](), [src/models/minimax-m3.cpp:78-82]().
- **Shared Experts:** Always-active FFN blocks (`ffn_gate_shexp`, `ffn_up_shexp`, `ffn_down_shexp`) that provide stable dense representations [src/models/qwen35moe.cpp:100-103](), [src/models/minimax-m3.cpp:85-87]().
- **Heterogeneous & Multi-Layer MoE:** Models like Nemotron-H support per-layer expert counts and latent projection layers (`ffn_latent_down`, `ffn_latent_up`) [src/models/nemotron-h.cpp:23-44](), [src/models/nemotron-h.cpp:111-128]().

### MoE Transformer Dataflow

```mermaid
graph LR
    TokenInput["Input Token Embeddings"]
    GateInput["Gate Projection\n(layer.ffn_gate_inp)"]
    Router["Top-K Expert Router\n(ffn_exp_probs_b)"]
    Experts["Routed & Shared Expert FFNs\n(ffn_down_exps / ffn_down_shexp)"]
    Combine["Weighted Expert Combination"]
    Residual["Residual Connection"]
    LayerOutput["Layer Output"]

    TokenInput --> GateInput --> Router --> Experts --> Combine --> Residual --> LayerOutput
```

Sources: [src/models/qwen35moe.cpp:95-104](), [src/models/minimax-m3.cpp:78-88](), [src/models/nemotron-h.cpp:111-128]()

---

## Model Conversion: Python Conversion Modules

Per-architecture Python modules in `conversion/` parse checkpoints from HuggingFace, perform tensor renaming or dimension adjustments, and emit GGUF files [conversion/gemma.py:1-35]().

### Mapping Natural Language Checkpoints to Conversion Modules

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        HF_GEMMA["GemmaForCausalLM"]
        HF_QWEN["Qwen2ForCausalLM"]
        HF_LLAMA["LlamaForCausalLM"]
    end

    subgraph "CodeEntitySpace"
        MOD_GEMMA["conversion/gemma.py\n(GemmaModel)"]
        MOD_QWEN["conversion/glm.py\n(ChatGLMModel)"]
        BASE_MODEL["conversion/base.py\n(ModelBase)"]
        GGUF_WRITER["gguf.GGUFWriter"]
    end

    HF_GEMMA --> MOD_GEMMA
    HF_QWEN --> MOD_QWEN
    HF_LLAMA --> BASE_MODEL

    MOD_GEMMA --> BASE_MODEL
    MOD_QWEN --> BASE_MODEL
    BASE_MODEL --> GGUF_WRITER
```

Sources: [conversion/gemma.py:17-128](), [conversion/base.py:1-25]()

---

## Summary Table: Architecture Categories and Examples

| Category | Characteristics | Key Implementation Files |
|---|---|---|
| **Transformer Dense** | Standard decoder blocks, LayerNorm / RMSNorm variants | `src/models/gemma4.cpp`, `src/models/llama.cpp` |
| **Hybrid (MLA, SWA, GDelta)** | Latent attention, sliding window, and gated delta recurrent layers | `src/models/qwen35.cpp`, `src/models/delta-net-base.cpp`, `src/models/glm5-next.cpp` |
| **Mixture-of-Experts (MoE)** | Routed and shared expert FFNs, group gating, mHC streams | `src/models/qwen35moe.cpp`, `src/models/deepseek4.cpp`, `src/models/nemotron-h.cpp` |
| **Recurrent SSM** | 1D convolution and parallel associative scan, Mamba blocks | `src/models/mamba-base.cpp`, `src/models/nemotron-h.cpp` |
| **Advanced Hyper-Connections** | mHC routing, QSA/MSA indexers, multi-token prediction | `src/models/deepseek4.cpp`, `src/models/qwen4exp.cpp`, `src/models/minimax-m3.cpp`, `src/models/glm-dsa.cpp` |

Sources: [src/models/qwen35.cpp:4-30](), [src/models/delta-net-base.cpp:8-51](), [src/models/deepseek4.cpp:11-72](), [src/models/qwen4exp.cpp:26-127](), [src/models/minimax-m3.cpp:13-39](), [src/models/glm-dsa.cpp:29-72]()

---

## References

- C++ Model Implementations: `src/models/deepseek4.cpp`, `src/models/qwen35.cpp`, `src/models/qwen35moe.cpp`, `src/models/qwen4exp.cpp`, `src/models/glm5-next.cpp`, `src/models/minimax-m3.cpp`, `src/models/glm-dsa.cpp`, `src/models/nemotron-h.cpp`
- Recurrent & DeltaNet Builders: `src/models/delta-net-base.cpp`, `src/models/mamba-base.cpp`
- Python Conversion Modules: `conversion/gemma.py`, `conversion/base.py`, `conversion/glm.py`

Sources: [src/models/deepseek4.cpp:1-72](), [src/models/qwen35.cpp:1-31](), [src/models/qwen35moe.cpp:1-34](), [src/models/qwen4exp.cpp:1-127](), [src/models/glm5-next.cpp:1-59](), [src/models/minimax-m3.cpp:1-39](), [src/models/glm-dsa.cpp:1-72](), [src/models/nemotron-h.cpp:1-47](), [src/models/delta-net-base.cpp:1-51]()

---

# Page: GGML Tensor Library

# GGML Tensor Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-impl.h](ggml/src/ggml-impl.h)
- [ggml/src/ggml.c](ggml/src/ggml.c)
- [tests/test-alloc.cpp](tests/test-alloc.cpp)

</details>



## Purpose and Scope

This page provides a high-level overview of the GGML library (`ggml/`), which serves as the foundation tensor computation engine and runtime substrate for `llama.cpp`. GGML enables efficient multi-dimensional tensor operations, computation graph orchestration, and backend hardware abstraction critical for high-performance large language model (LLM) inference.

As a parent page, this documentation covers the architecture, core components, and integration approach of GGML. Deep dives into its internal mechanics and backend implementations are delegated to child pages:

- **[GGML Core Architecture](#4.1)** — Explores tensors (`ggml_tensor`), operations, computation graphs (`ggml_cgraph`), memory allocators (`ggml-alloc`), the GGUF binary format, and the optimizer (`ggml-opt`).
- **[Backend System and Registration](#4.2)** — Describes the unified backend plugin framework, dynamic backend loading, device management, and registration mechanics (`ggml-backend-reg`).
- **[CPU Backend Implementation](#4.3)** — Details the CPU backend across diverse architectures (x64, ARM, RISC-V, s390x, LoongArch), SIMD optimizations, KleidiAI support, weight repacking strategies, and specialized SGEMM in llamafile.
- **[Quantization in GGML](#4.4)** — Covers the type system for quantized tensors, various quant formats, dequantization techniques, and tooling (`gguf-py` quants.py).

Sources: `ggml/include/ggml.h:1-30`(), `ggml/src/ggml.c:1-15`()

---

## What GGML Is

GGML is a lightweight C library, augmented with C++ backend implementations, designed to provide a minimal yet powerful tensor computation substrate primarily for machine learning inference. Its core capabilities include:

- **Multi-dimensional tensors** (`ggml_tensor`): Supports up to 4-dimensional tensors with native floating-point types like FP32, FP16, BF16, as well as an extensive set of block quantized formats optimized for memory and compute efficiency `[ggml/include/ggml.h:49-71]()`, `[ggml/src/ggml-cpu/ggml-cpu.c:215-240]()`.

- **Tensor operations**: Implements a broad range of tensor operators (`enum ggml_op`) including element-wise arithmetic, matrix multiplication, transpositions, convolutions, and advanced fused ops for neural network primitives `[ggml/src/ggml-cpu/ops.h:29-93]()`, `[ggml/src/ggml-cpu/ops.cpp:15-44]()`.

- **Computation graphs** (`ggml_cgraph`): Graph-based representation where tensors and operations form nodes in a directed acyclic graph. This allows controlled, reusable forward and backward computations with pre-planned memory allocations `[ggml/include/ggml.h:50-60]()`.

- **Hardware abstraction**: Defines a modular backend interface to support execution on CPUs, GPUs, and accelerators. It manages devices, memory buffers, and scheduling uniformly across diverse hardware `[ggml/src/ggml.c:5-9]()`.

### GGML Role in llama.cpp

GGML acts as the core numeric foundation underneath `llama.cpp`, powering model loading, inference execution, efficient memory management, and quantized tensor operations. Its design aligns with `llama.cpp`'s goals of low latency, cross-platform portability, and small memory footprint.

Sources: `ggml/include/ggml.h:1-190`(), `ggml/src/ggml-cpu/ggml-cpu.c:215-240`()

---

## Core Architecture and Compute Model

The GGML core runtime operates around context-based computation graph evaluation:

1. **Context** (`ggml_context`): A pre-allocated memory arena managing all tensor and graph metadata allocations to avoid runtime heap overhead.

2. **Tensors** (`ggml_tensor`): Multi-dimensional arrays storing data pointers, shape dimensions (`ne`), strides (`nb`), data type, and links to input tensors forming computational dependencies `[ggml/include/ggml.h:117-170]()`.

3. **Operations and Graphs**: Users build computation graphs by connecting operations producing tensors. Each tensor node holds references to its source tensors to maintain the graph structure (`ggml_cgraph`).

4. **Execution**: Graphs are planned for memory usage and parallel execution across available threads and devices. Execution happens via graph compute routines managed by backend allocators like `ggml_tallocr` and `ggml_dyn_tallocr` `[ggml/src/ggml-alloc.c:58-130]()`.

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

Sources: `ggml/include/ggml.h:35-190`(), `ggml/src/ggml-alloc.c:58-130`()

For detailed discussion on tensor layout, graph planning, autodiff support, and memory management, see the [GGML Core Architecture](#4.1) child page.

---

## Backend System and Registration

GGML provides a unified, extensible backend framework abstracting hardware specifics to support multiple devices and buffer types:

- **Backend Devices** (`ggml_backend_dev_t`): Represent physical or virtual compute units such as CPUs or GPUs. Provide methods to query device type and capabilities `[tests/test-alloc.cpp:115-128]()`.

- **Backend Buffer Types** (`ggml_backend_buffer_type_t`): Describe buffer allocation semantics, alignment, maximum sizes, and memory management for tensor data on devices `[tests/test-alloc.cpp:37-88]()`.

- **Backend Buffers** (`ggml_backend_buffer_t`): Concrete memory allocations on devices used to store tensor data `[tests/test-alloc.cpp:43-48]()`.

- **Backends** (`ggml_backend_t`): Encapsulate execution logic including graph planning and computation tailored to the underlying device and buffer types `[tests/test-alloc.cpp:130-173]()`.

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

Sources: `tests/test-alloc.cpp:35-173`()

Dynamic backend registration allows built-in and external backends to be discovered and integrated at runtime, enabling support for emerging accelerators or specialized hardware without modifying the core codebase. For implementation details, see the [Backend System and Registration](#4.2) child page.

---

## CPU Backend Implementation

The CPU backend is the primary reference execution engine in GGML, providing multi-threaded and SIMD-optimized computation:

- **Multi-Architecture Support**: Supports diverse architectures including x86_64, ARM (with NEON and SVE), RISC-V, s390x, and LoongArch processors `[ggml/src/ggml-cpu/ggml-cpu.c:46-56]()`.

- **Thread Pool and Scheduling**: Implements a thread pool abstraction and compute configuration to schedule parallel execution across CPU cores efficiently `[ggml/src/ggml-cpu/ggml-cpu.c:207-213]()`.

- **SIMD-Optimized Kernels**: Provides highly optimized routines for vector operations, quantized dot-products, and matrix multiplications leveraging architecture-specific instruction sets via `ggml_vec_dot_t` and related traits `[ggml/src/ggml-cpu/ggml-cpu.c:218-240]()`.

- **Third-Party Integrations**: Supports integration with KleidiAI optimizations, llamafile SGEMM algorithms (`ggml/src/ggml-cpu/llamafile/sgemm.h`), and weight repacking strategies to maximize performance `[ggml/src/ggml-cpu/ggml-cpu.c:50-52]()`.

### CPU Backend Key Components

```mermaid
classDiagram
    class ggml_backend_cpu_context {
        +int n_threads
        +ggml_threadpool_t threadpool
    }

    class ggml_type_traits_cpu {
        +ggml_from_float_t from_float
        +ggml_vec_dot_t vec_dot
        +enum ggml_type vec_dot_type
        +int nrows
    }

    ggml_type_traits_cpu "1" -- "*" ggml_backend_cpu_context : "processed by"
```

Sources: `ggml/src/ggml-cpu/ggml-cpu.c:46-240`()

Comprehensive details on CPU backend ISA variants, SIMD utilization, threading control, and backend-internal optimizations appear in the [CPU Backend Implementation](#4.3) child page.

---

## Quantization in GGML

GGML employs an advanced block quantization framework to compress tensor data for memory reduction and faster inference:

- **Quantization Formats**: Supports a variety of quantized types such as `Q4_0`, `Q2_0`, `Q8_0`, and K-quant variants. These formats pack multiple values into efficient blocks using scale factors and bit packing `[ggml/src/ggml-cpu/ggml-cpu.c:218-240]()`.

- **Dequantization and Accelerated Dot Products**: Registered CPU type traits (`ggml_type_traits_cpu`) provide conversion functions and fused dot-product kernels that operate directly on quantized representations to avoid expensive runtime conversions `[ggml/src/ggml-cpu/ggml-cpu.c:218-240]()`.

- **Quantization Tooling**: Python tools under `gguf-py` enable analysis and conversion of quantized data formats facilitating usage and experimentation.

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

Sources: `ggml/src/ggml-cpu/ggml-cpu.c:218-240`()

A complete explanation of the quantization type system, numeric properties, and implementation techniques is available in the [Quantization in GGML](#4.4) child page.

---

## Summary Diagram: From Natural Language Space to Code Entity Space in GGML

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
    Code_ggml_alloc_c["ggml/src/ggml-alloc.c"]
    Code_test_alloc_cpp["tests/test-alloc.cpp"]

    NL_TensorOps --> Code_ggml_h : "Defines struct ggml_tensor, enum ggml_op"
    NL_Tensors --> Code_ggml_h : "Tensors and memory layout"
    NL_Graphs --> Code_ggml_c : "Graph execution, planning"
    NL_Backends --> Code_test_alloc_cpp : "Backend buffer and device abstractions"
    NL_Quantization --> Code_ggml_cpu_c : "Quant types and kernels"

    Code_ggml_h --> Code_ggml_c : "Implements core tensor & graph"
    Code_ggml_alloc_c --> Code_ggml_c : "Memory allocator"
```

Sources: `ggml/include/ggml.h:1-190`(), `ggml/src/ggml.c:1-75`(), `ggml/src/ggml-cpu/ggml-cpu.c:215-240`(), `ggml/src/ggml-alloc.c:50-130`(), `tests/test-alloc.cpp:35-173`()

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

- [examples/convert-llama2c-to-ggml/convert-llama2c-to-ggml.cpp](examples/convert-llama2c-to-ggml/convert-llama2c-to-ggml.cpp)
- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/include/gguf.h](ggml/include/gguf.h)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-impl.h](ggml/src/ggml-impl.h)
- [ggml/src/ggml.c](ggml/src/ggml.c)
- [ggml/src/gguf.cpp](ggml/src/gguf.cpp)
- [tests/test-alloc.cpp](tests/test-alloc.cpp)
- [tests/test-gguf.cpp](tests/test-gguf.cpp)

</details>



## Purpose and Scope

This page provides a technical overview of the core architecture of GGML, the tensor computation library underlying the `llama.cpp` codebase. GGML implements tensors, tensor operations (ops), computation graphs, memory management (`ggml-alloc`), the GGUF binary format for model storage, and an optimization framework (`ggml-opt`). It serves as a high-performance foundation for machine learning workloads including inference and fine-tuning.

Key focus areas include the internal representation of tensors and ops, graph building and execution, memory allocation strategies, the GGUF format design, and the optimizer subsystem. Detailed references to core structs, functions, and data flow between components are included, along with mermaid diagrams linking conceptual components to code entities.

Sources: [ggml/include/ggml.h:1-75](), [ggml/src/ggml-alloc.c:1-92](), [ggml/src/ggml.c:57-70]()

---

## Tensor Representation

### Structure: `ggml_tensor`

The centerpiece of GGML's data representation is the `ggml_tensor` struct defined in `ggml.h`. It encapsulates metadata and raw data for multi-dimensional tensors (up to 4D defined by `GGML_MAX_DIMS`) with a flexible layout. Key attributes include:

- **`type`**: The data type of the tensor elements [ggml/include/ggml.h:38-48]().
- **`ne[GGML_MAX_DIMS]`**: Number of elements in each dimension [ggml/include/ggml.h:49-50]().
- **`nb[GGML_MAX_DIMS]`**: Byte stride for each dimension to support non-contiguous layouts like views or transpositions [ggml/include/ggml.h:49-50]().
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

Data is stored in row-major order with explicit byte strides (`nb[]`) for each dimension, permitting support for tensor views, slices, and transpositions without memory reallocation or copying [ggml/include/ggml.h:49-50](). Helper functions such as `ggml_is_contiguous()` and layout checks in `ggml-impl.h` determine memory layout properties [ggml/src/ggml-impl.h:75-88]().

Sources: [ggml/include/ggml.h:38-61](), [ggml/src/ggml-impl.h:75-88]()

---

## Type System and Quantization

### Supported Data Types

GGML supports a comprehensive type system for tensors, spanning floating-point (`F32`, `F16`, `BF16`), signed integers (`I8`, `I32`), and custom compressed quantization formats (`Q4_0`, `Q5_0`, `Q8_0`, `Q1_0`, `Q2_0`) managed via CPU type traits structures [ggml/include/ggml.h:38-48](), [ggml/src/ggml-cpu/ggml-cpu.c:218-239]().

Diagram: CPU Type Traits Architecture
```mermaid
---
title: "CPU Type Traits Architecture"
---
graph TD
    GGMLTypeTraits["struct ggml_type_traits_cpu"] --> FromFloat["from_float"]
    GGMLTypeTraits --> VecDot["vec_dot"]
    GGMLTypeTraits --> VecDotType["vec_dot_type"]
    GGMLTypeTraits --> NRows["nrows"]
```

Sources: [ggml/include/ggml.h:38-48](), [ggml/src/ggml-cpu/ggml-cpu.c:218-239]()

---

## Computational Graph Abstraction

GGML constructs computations as directed acyclic graphs (DAGs) represented by graph structures where each tensor node references its source tensors (`src[]`) and the operation (`op`) that produces it [ggml/include/ggml.h:51-54]().

### Graph Construction Workflow

- Allocate a context and initialize graph structures [ggml/include/ggml.h:38-60]().
- Create tensors via `ggml_new_tensor_*()` calls [ggml/include/ggml.h:38-60]().
- Define operations using API functions like `ggml_add()`, `ggml_mul_mat()`, and unary/binary operators [ggml/include/ggml.h:38-60]().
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
- In-place operations are detected via `ggml_op_can_inplace()` to allow buffer reuse for operations like scale, add, silu backprop, and rms norm [ggml/src/ggml-alloc.c:22-48]().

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

- **Header**: Contains magic number (`GGUF_MAGIC` / `GGML_FILE_MAGIC`) and version (`GGUF_VERSION`) [ggml/include/gguf.h:41-42]().
- **Metadata (Key-Value Pairs)**: Stores general model and tokenizer info using typed key-value pairs via `gguf_context` and `gguf_kv` [ggml/include/gguf.h:53-70](), [ggml/src/gguf.cpp:133-212]().
- **Tensor Info**: Per-tensor metadata including name, dimensions, data type, and offset via `gguf_tensor_info` [ggml/src/gguf.cpp:214-217]().
- **Tensor Data**: Serialized and aligned tensor data binary blob [ggml/include/gguf.h:1-25]().

Diagram: GGUF File Layout
```mermaid
---
title: "GGUF File Layout"
---
graph TD
    GGUF["struct gguf_context"] --> Header["Header (Magic + Version)"]
    Header --> Metadata["Metadata (std::vector<struct gguf_kv>)"]
    Metadata --> TensorInfo["Tensor Info (std::vector<struct gguf_tensor_info>)"]
    TensorInfo --> TensorData["Tensor Data Binary Blob"]
```

Sources: [ggml/include/gguf.h:34-70](), [ggml/src/gguf.cpp:133-226]()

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

GGML abstracts execution over hardware via backend interfaces (`ggml_backend`, `ggml_backend_buffer_type`, `ggml_backend_device`) [ggml/include/ggml.h:38-75](), [ggml/src/ggml-alloc.c:58-89](). Execution plans and device descriptors coordinate tensor allocation and kernel dispatch across CPU and hardware accelerators.

Sources: [ggml/include/ggml.h:38-75](), [ggml/src/ggml-alloc.c:58-89]()

---

## Summary

GGML provides the computational substrate for `llama.cpp` featuring:
- Multi-dimensional tensor representations supporting non-contiguous layouts (`ggml_tensor`) [ggml/include/ggml.h:38-57]().
- Floating-point and quantized types integrated with vectorization traits (`ggml_type_traits_cpu`) [ggml/include/ggml.h:38-48](), [ggml/src/ggml-cpu/ggml-cpu.c:218-239]().
- Computation graphs as lazily evaluated DAGs [ggml/include/ggml.h:51-54]().
- Memory allocators tuned for different tensor lifetimes (`ggml_tallocr`, `ggml_dyn_tallocr`) [ggml/src/ggml-alloc.c:58-130]().
- GGUF binary format for serialization and `mmap` loading (`gguf_context`) [ggml/include/gguf.h:34-70]().
- Optimization framework for fine-tuning workloads [ggml/include/ggml.h:38-75]().
- Backend abstraction layer for hardware portability [ggml/src/ggml-alloc.c:58-92]().

Sources: [ggml/include/ggml.h:1-75](), [ggml/src/ggml-alloc.c:1-192](), [ggml/src/ggml.c:57-70](), [ggml/include/gguf.h:34-70]()

---

# Page: Backend System and Registration

# Backend System and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [common/CMakeLists.txt](common/CMakeLists.txt)
- [docs/build.md](docs/build.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [ggml/CMakeLists.txt](ggml/CMakeLists.txt)
- [ggml/include/ggml-backend.h](ggml/include/ggml-backend.h)
- [ggml/src/CMakeLists.txt](ggml/src/CMakeLists.txt)
- [ggml/src/ggml-backend-impl.h](ggml/src/ggml-backend-impl.h)
- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend-reg.cpp](ggml/src/ggml-backend-reg.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [ggml/src/ggml-cuda/CMakeLists.txt](ggml/src/ggml-cuda/CMakeLists.txt)
- [ggml/src/ggml-hip/CMakeLists.txt](ggml/src/ggml-hip/CMakeLists.txt)
- [ggml/src/ggml-musa/CMakeLists.txt](ggml/src/ggml-musa/CMakeLists.txt)
- [tools/server/CMakeLists.txt](tools/server/CMakeLists.txt)

</details>



## Purpose and Scope

This page explains GGML’s backend abstraction and registration system: how backend implementations expose devices, how applications enumerate those devices, and how builds can enable runtime loading of backend plugins. It also covers the buffer-allocation interface, device selection, and the ggml-backend scheduler layer. [ggml/include/ggml-backend.h:1-100](), [ggml/src/ggml-backend-reg.cpp:1-251](), [ggml/src/ggml-backend.cpp:32-92](), [ggml/CMakeLists.txt:85-88]()

The focus is the shared GGML backend layer, rather than the kernels or implementation details of any single accelerator. The repository describes support for CPU, CUDA, HIP, Metal, Vulkan, SYCL, and other backends. [README.md:60-96]()

Sources: [ggml/include/ggml-backend.h:1-100](), [ggml/src/ggml-backend-reg.cpp:1-251](), [ggml/src/ggml-backend.cpp:32-92](), [ggml/CMakeLists.txt:85-88](), [README.md:60-96]()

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

Backends compiled into GGML register through backend-specific registration functions, which are selected according to build configuration. The registry collects backend registrations and their devices for later enumeration. [ggml/src/ggml-backend-reg.cpp:115-174]()

The project supports a range of backends, including BLAS, CANN, CUDA, HIP, Hexagon, IBM zDNN, MUSA, Metal, OpenCL, OpenVINO, RPC, SYCL, VirtGPU, Vulkan, WebGPU, and ZenDNN. [README.md:60-96]()

| Backend family | Example registration function |
|---|---|
| CUDA | `ggml_backend_cuda_reg()` [ggml/src/ggml-backend-reg.cpp:115-174]() |
| Metal | `ggml_backend_metal_reg()` [ggml/src/ggml-backend-reg.cpp:115-174]() |
| SYCL | `ggml_backend_sycl_reg()` [ggml/src/ggml-backend-reg.cpp:115-174]() |
| Vulkan | `ggml_backend_vk_reg()` [ggml/src/ggml-backend-reg.cpp:115-174]() |
| CPU | `ggml_backend_cpu_reg()` [ggml/src/ggml-backend-reg.cpp:115-174]() |
| RPC | `ggml_backend_rpc_reg()` [ggml/src/ggml-backend-reg.cpp:115-174]() |

Sources: [ggml/src/ggml-backend-reg.cpp:115-174](), [README.md:60-96]()

### Dynamic Backend Loading

Dynamic backend loading is controlled by `GGML_BACKEND_DL`. The GGML CMake configuration declares this option and the `GGML_BACKEND_DIR` cache path; dynamic backend loading requires shared libraries. [ggml/CMakeLists.txt:85-88](), [ggml/src/CMakeLists.txt:182-185]()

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

Sources: [ggml/src/ggml-backend-reg.cpp:111-251](), [ggml/CMakeLists.txt:85-88](), [ggml/src/CMakeLists.txt:182-185]()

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

This diagram maps the general concepts of the backend registry, dynamic loading, and device registration to their corresponding code entities in `ggml-backend-reg.cpp` and CMake files. [ggml/src/ggml-backend-reg.cpp:111-251](), [ggml/CMakeLists.txt:85-88]()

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

- [docs/build-s390x.md](docs/build-s390x.md)
- [ggml/cmake/ggml-config.cmake.in](ggml/cmake/ggml-config.cmake.in)
- [ggml/include/ggml-cpu.h](ggml/include/ggml-cpu.h)
- [ggml/src/ggml-common.h](ggml/src/ggml-common.h)
- [ggml/src/ggml-cpu/CMakeLists.txt](ggml/src/ggml-cpu/CMakeLists.txt)
- [ggml/src/ggml-cpu/arch-fallback.h](ggml/src/ggml-cpu/arch-fallback.h)
- [ggml/src/ggml-cpu/arch/arm/cpu-feats.cpp](ggml/src/ggml-cpu/arch/arm/cpu-feats.cpp)
- [ggml/src/ggml-cpu/arch/arm/quants.c](ggml/src/ggml-cpu/arch/arm/quants.c)
- [ggml/src/ggml-cpu/arch/arm/repack.cpp](ggml/src/ggml-cpu/arch/arm/repack.cpp)
- [ggml/src/ggml-cpu/arch/loongarch/quants.c](ggml/src/ggml-cpu/arch/loongarch/quants.c)
- [ggml/src/ggml-cpu/arch/powerpc/quants.c](ggml/src/ggml-cpu/arch/powerpc/quants.c)
- [ggml/src/ggml-cpu/arch/riscv/quants.c](ggml/src/ggml-cpu/arch/riscv/quants.c)
- [ggml/src/ggml-cpu/arch/riscv/repack.cpp](ggml/src/ggml-cpu/arch/riscv/repack.cpp)
- [ggml/src/ggml-cpu/arch/s390/quants.c](ggml/src/ggml-cpu/arch/s390/quants.c)
- [ggml/src/ggml-cpu/arch/s390/repack.cpp](ggml/src/ggml-cpu/arch/s390/repack.cpp)
- [ggml/src/ggml-cpu/arch/wasm/quants.c](ggml/src/ggml-cpu/arch/wasm/quants.c)
- [ggml/src/ggml-cpu/arch/x86/quants.c](ggml/src/ggml-cpu/arch/x86/quants.c)
- [ggml/src/ggml-cpu/arch/x86/repack.cpp](ggml/src/ggml-cpu/arch/x86/repack.cpp)
- [ggml/src/ggml-cpu/ggml-cpu-impl.h](ggml/src/ggml-cpu/ggml-cpu-impl.h)
- [ggml/src/ggml-cpu/ggml-cpu.cpp](ggml/src/ggml-cpu/ggml-cpu.cpp)
- [ggml/src/ggml-cpu/kleidiai/CMakeLists.txt](ggml/src/ggml-cpu/kleidiai/CMakeLists.txt)
- [ggml/src/ggml-cpu/kleidiai/kernels.cpp](ggml/src/ggml-cpu/kleidiai/kernels.cpp)
- [ggml/src/ggml-cpu/kleidiai/kernels.h](ggml/src/ggml-cpu/kleidiai/kernels.h)
- [ggml/src/ggml-cpu/kleidiai/kleidiai.cpp](ggml/src/ggml-cpu/kleidiai/kleidiai.cpp)
- [ggml/src/ggml-cpu/llamafile/sgemm.cpp](ggml/src/ggml-cpu/llamafile/sgemm.cpp)
- [ggml/src/ggml-cpu/llamafile/sgemm.h](ggml/src/ggml-cpu/llamafile/sgemm.h)
- [ggml/src/ggml-cpu/quants.c](ggml/src/ggml-cpu/quants.c)
- [ggml/src/ggml-cpu/quants.h](ggml/src/ggml-cpu/quants.h)
- [ggml/src/ggml-cpu/repack.cpp](ggml/src/ggml-cpu/repack.cpp)
- [ggml/src/ggml-cpu/repack.h](ggml/src/ggml-cpu/repack.h)
- [ggml/src/ggml-cpu/simd-mappings.h](ggml/src/ggml-cpu/simd-mappings.h)
- [ggml/src/ggml-cpu/vec.cpp](ggml/src/ggml-cpu/vec.cpp)
- [ggml/src/ggml-cpu/vec.h](ggml/src/ggml-cpu/vec.h)
- [ggml/src/ggml-feats.h](ggml/src/ggml-feats.h)
- [ggml/src/ggml-quants.c](ggml/src/ggml-quants.c)
- [ggml/src/ggml-quants.h](ggml/src/ggml-quants.h)
- [tests/test-quantize-fns.cpp](tests/test-quantize-fns.cpp)

</details>



## Purpose and Scope

This page details the CPU backend implementation within GGML, which underpins high-performance LLM inference in `llama.cpp` on CPU platforms. The CPU backend serves as a foundational compute substrate supporting multiple architectures (x64, ARM, RISC-V, s390x, LoongArch) with extensive SIMD optimizations, runtime feature detection, custom buffer types, KleidiAI integration, SpacemIT RISC-V Vector (`RVV`) kernels, and tiled matrix multiplication.

Sources: [ggml/src/ggml-cpu/CMakeLists.txt:20-63](), [ggml/src/ggml-cpu/ggml-cpu.cpp:42-74]()

---

## Architecture Overview

The CPU backend is implemented as a modular component within the GGML backend registry system. It provides standard tensor buffer management, multi-threaded task distribution via threadpools, and graph execution routines.

### CPU Backend Architecture Stack

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Sys["Dispatch graph computation to multi-threaded CPU backend context"]
    end

    subgraph "CodeEntitySpace"
        App["llama_context"]
        Graph["ggml_cgraph"]
        RegInit["ggml_backend_cpu_reg"]
        CPUReg["ggml_backend_reg_t"]
        InitFn["ggml_backend_cpu_init"]
        CPUBackend["ggml_backend_t"]
        CPUContext["ggml_backend_cpu_context"]
        GraphCompute["ggml_backend_cpu_graph_compute"]
        ComputeForward["ggml_graph_compute"]
    end
    
    NL_Sys --> App
    App --> Graph
    Graph --> RegInit
    RegInit --> CPUReg
    CPUReg --> InitFn
    InitFn --> CPUBackend
    CPUBackend --> CPUContext
    CPUContext --> GraphCompute
    GraphCompute --> ComputeForward
```
Sources: [ggml/src/ggml-cpu/ggml-cpu.cpp:42-191]()

### Key Backend Interface Components

| Component | Type | Purpose | Location |
| :--- | :--- | :--- | :--- |
| `ggml_backend_cpu_context` | Struct | Manages thread counts, threadpools, work buffers, and abort callbacks. | [ggml/src/ggml-cpu/ggml-cpu.cpp:99-110]() |
| `ggml_backend_cpu_graph_compute` | Function | Executes a `ggml_cgraph` structure using the CPU backend threadpool and work memory. | [ggml/src/ggml-cpu/ggml-cpu.cpp:170-191]() |
| `ggml_backend_cpu_get_extra_buffer_types` | Function | Registers accelerated hardware buffer types (AMX, SpacemIT RVV, KleidiAI, Repack). | [ggml/src/ggml-cpu/ggml-cpu.cpp:42-74]() |
| `ggml_compute_params` | Struct | Defines thread parameters (`ith`, `nth`), work buffers, and threadpool pointers for kernel execution. | [ggml/src/ggml-cpu/ggml-cpu-impl.h:18-30]() |

Sources: [ggml/src/ggml-cpu/ggml-cpu.cpp:42-191](), [ggml/src/ggml-cpu/ggml-cpu-impl.h:18-30]()

---

## Instruction Set Variants and Feature Detection

The CPU backend integrates support for diverse hardware architectures, utilizing runtime feature flags and compile-time target selections.

*   **x86/x64**: Leverages AVX, AVX2, AVX-512, and AVX512BF16 instructions [ggml/src/ggml-cpu/vec.cpp:148-172](), alongside AMX extensions for Intel Sapphire Rapids via specialized buffer allocation [ggml/src/ggml-cpu/ggml-cpu.cpp:46-50]().
*   **ARM**: Employs ARM NEON, SVE, SVE2 widened operations (`svmlalb_f32`), and DotProd instructions [ggml/src/ggml-cpu/vec.h:17-39](), along with architecture-specific quantization and repack routines [ggml/src/ggml-cpu/arch/arm/repack.cpp:27-49]().
*   **RISC-V**: Supports standard RISC-V Vector (RVV) extensions (`__riscv_v`) with dynamic vector length utilization [ggml/src/ggml-cpu/simd-mappings.h:17-21](), including specialized vector vector-multiply-accumulate primitives [ggml/src/ggml-cpu/llamafile/sgemm.cpp:183-189]().
*   **s390x & LoongArch**: Supports IBM Z vector facilities (`VXE`, `VXE2`) [ggml/src/ggml-cpu/ggml-cpu-impl.h:65-72]() and LoongArch/WASM optimization fallbacks [ggml/src/ggml-cpu/arch-fallback.h:1-117]().

Sources: [ggml/src/ggml-cpu/ggml-cpu.cpp:46-50](), [ggml/src/ggml-cpu/ggml-cpu-impl.h:65-72](), [ggml/src/ggml-cpu/simd-mappings.h:17-21](), [ggml/src/ggml-cpu/vec.h:17-39](), [ggml/src/ggml-cpu/vec.cpp:148-172](), [ggml/src/ggml-cpu/arch/arm/repack.cpp:27-49](), [ggml/src/ggml-cpu/arch-fallback.h:1-117]()

---

## SIMD Mappings, Vectorized Kernels, and Tiled Matmul

Fundamental mathematical primitives (dot products, activations, reductions) are implemented in `vec.cpp` and `vec.h` using architecture-specific SIMD primitives.

### Vectorized Dot Product & Tiled GEMM Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Op["Compute vectorized dot products and tensor reductions across SIMD registers"]
    end

    subgraph "CodeEntitySpace"
        VecDot["ggml_vec_dot_f32"]
        VecDotBF16["ggml_vec_dot_bf16"]
        VecAdd["ggml_vec_add_f32"]
        VecLoad["GGML_F32_VEC_LOAD"]
        VecFMA["GGML_F32_VEC_FMA"]
    end

    NL_Op --> VecDot
    VecDot --> VecDotBF16
    VecDot --> VecAdd
    VecDot --> VecLoad
    VecDot --> VecFMA
```
Sources: [ggml/src/ggml-cpu/vec.h:70-102](), [ggml/src/ggml-cpu/vec.cpp:11-137]()

- `ggml_vec_dot_f32` executes highly unrolled vector dot products across SVE, RVV, and generic SIMD backends [ggml/src/ggml-cpu/vec.cpp:11-137]().
- `ggml_vec_dot_bf16` implements block-wise dot products utilizing AVX-512 BF16 dot-product instructions (`_mm512_dpbf16_ps`) [ggml/src/ggml-cpu/vec.cpp:139-173]().
- `ggml_vec_add_f32` provides vectorized element-wise addition using AVX2 load and add intrinsics [ggml/src/ggml-cpu/vec.h:89-102]().

Sources: [ggml/src/ggml-cpu/vec.h:70-102](), [ggml/src/ggml-cpu/vec.cpp:11-137]()

---

## Repack Operations

Repacking transforms quantized tensor weights into interleaved layouts optimized for SIMD execution units, improving cache locality during GEMV and GEMM workloads.

- Specialized block structures (e.g., `block_q8_0x4`) interleave quantization blocks to match vector register lane layouts [ggml/src/ggml-cpu/repack.cpp:52-88]().
- Fallback mapping macros in `arch-fallback.h` transparently bind generic implementations when native architecture routines are absent [ggml/src/ggml-cpu/arch-fallback.h:1-77]().
- ARM-specific quantization and repack routines (`ggml_quantize_mat_q8_0_4x4`) leverage NEON instructions to compute absolute maximums and round scaled integers efficiently [ggml/src/ggml-cpu/arch/arm/repack.cpp:69-135]().

Sources: [ggml/src/ggml-cpu/arch-fallback.h:1-77](), [ggml/src/ggml-cpu/repack.cpp:52-88](), [ggml/src/ggml-cpu/arch/arm/repack.cpp:69-135]()

---

## KleidiAI and llamafile SGEMM

### KleidiAI Integration
KleidiAI provides ARM-optimized micro-kernels targeting SME, dotproduct, and i8mm instruction sets [ggml/src/ggml-cpu/kleidiai/kleidiai.cpp:52-74](). It detects runtime CPU capabilities, counts Streaming Mode Compute Units (SMCUs), and provides high-performance quantization and multiplication support [ggml/src/ggml-cpu/kleidiai/kleidiai.cpp:65-195]().

### llamafile SGEMM Kernel
The `llamafile/sgemm.cpp` library implements multi-threaded CPU matrix multiplication optimized for contiguous $C = A^T \times B$ matrix operations [ggml/src/ggml-cpu/llamafile/sgemm.cpp:33-37]().
- Uses architectural vector registers (`VECTOR_REGISTERS`) to determine optimal unrolling depth [ggml/src/ggml-cpu/llamafile/sgemm.cpp:66-70]().
- Implements platform-specific `madd` templates for SSE, AVX, AVX-512, ARM NEON, and RISC-V Vector [ggml/src/ggml-cpu/llamafile/sgemm.cpp:133-195]().

Sources: [ggml/src/ggml-cpu/kleidiai/kleidiai.cpp:52-195](), [ggml/src/ggml-cpu/llamafile/sgemm.cpp:33-195]()

---

## Summary Table: CPU Backend Components and Responsibilities

| Area | Key Code Entities | Description |
| :--- | :--- | :--- |
| Backend Lifecycle | `ggml_backend_cpu_context`, `ggml_backend_cpu_graph_compute` | Manages threadpool execution, work buffers, and graph plan dispatch. |
| SIMD & Vector Dot | `ggml_vec_dot_f32`, `ggml_vec_dot_bf16`, `ggml_vec_add_f32` | Architecture-specific vectorized dot products and arithmetic operations. |
| Repack & Quantization | `ggml_quantize_mat_q8_0_4x4`, `arch-fallback.h` | Interleaves quantized weights for SIMD vector lane optimization. |
| KleidiAI & llamafile | `ggml_kleidiai_context`, `madd` | ARM SME/i8mm micro-kernels and multi-threaded SGEMM matrix multiplication. |

Sources: [ggml/src/ggml-cpu/ggml-cpu.cpp:42-191](), [ggml/src/ggml-cpu/vec.cpp:11-173](), [ggml/src/ggml-cpu/arch-fallback.h:1-77](), [ggml/src/ggml-cpu/kleidiai/kleidiai.cpp:52-74](), [ggml/src/ggml-cpu/llamafile/sgemm.cpp:33-195]()

---

# Page: Quantization in GGML

# Quantization in GGML

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-common.h](ggml/src/ggml-common.h)
- [ggml/src/ggml-cpu/llamafile/sgemm.cpp](ggml/src/ggml-cpu/llamafile/sgemm.cpp)
- [ggml/src/ggml-cpu/llamafile/sgemm.h](ggml/src/ggml-cpu/llamafile/sgemm.h)
- [ggml/src/ggml-cpu/simd-mappings.h](ggml/src/ggml-cpu/simd-mappings.h)
- [ggml/src/ggml-cpu/vec.cpp](ggml/src/ggml-cpu/vec.cpp)
- [ggml/src/ggml-cpu/vec.h](ggml/src/ggml-cpu/vec.h)
- [ggml/src/ggml-cuda/convert.cu](ggml/src/ggml-cuda/convert.cu)
- [ggml/src/ggml-cuda/convert.cuh](ggml/src/ggml-cuda/convert.cuh)
- [ggml/src/ggml-cuda/dequantize.cuh](ggml/src/ggml-cuda/dequantize.cuh)
- [ggml/src/ggml-cuda/getrows.cu](ggml/src/ggml-cuda/getrows.cu)
- [ggml/src/ggml-cuda/mmq-load-tiles.cuh](ggml/src/ggml-cuda/mmq-load-tiles.cuh)
- [ggml/src/ggml-cuda/mmq-vec-dot.cuh](ggml/src/ggml-cuda/mmq-vec-dot.cuh)
- [ggml/src/ggml-cuda/template-instances/mmq-instance-q1_0.cu](ggml/src/ggml-cuda/template-instances/mmq-instance-q1_0.cu)
- [ggml/src/ggml-cuda/vecdotq.cuh](ggml/src/ggml-cuda/vecdotq.cuh)
- [ggml/src/ggml-quants.c](ggml/src/ggml-quants.c)
- [ggml/src/ggml-quants.h](ggml/src/ggml-quants.h)
- [tests/test-quantize-fns.cpp](tests/test-quantize-fns.cpp)

</details>



## Purpose and Scope

This page describes GGML’s quantized block types, reference CPU quantization and dequantization functions, GPU-accelerated dequantization and quantization kernels, FP8/FP4 types, importance matrix (`imatrix`) quantization, and unit testing frameworks. It focuses on the internal implementation of tensor quantization in the GGML library.

Sources: [ggml/src/ggml-common.h:86-255](), [ggml/src/ggml-quants.c:37-226](), [tests/test-quantize-fns.cpp:1-133]()

---

## Overview

GGML represents low-bit values using fixed-size blocks where each block encapsulates packed quantized payloads alongside necessary scaling factors and metadata (such as minimum values or high-bit arrays). The structure layouts and block sizes are defined in `ggml-common.h` [ggml/src/ggml-common.h:180-255](), while reference quantizers and row dequantizers are declared and implemented in `ggml-quants.c` [ggml/src/ggml-quants.c:37-226](). Hardware-accelerated backends such as CUDA and CPU vector extensions implement matching device-side and SIMD-optimized dequantization routines, matrix multiplication dot-product kernels (`vec_dot`), and conversion functions [ggml/src/ggml-cuda/convert.cu:8-41](), [ggml/src/ggml-cpu/vec.h:70-74]().

Sources: [ggml/src/ggml-common.h:180-255](), [ggml/src/ggml-quants.c:37-226](), [ggml/src/ggml-cuda/convert.cu:8-41](), [ggml/src/ggml-cpu/vec.h:70-74]()

---

## GGML Type System and Quantization Formats

`QK_*` macros specify the number of dequantized elements per block, and `QK_K` (256) defines the super-block size [ggml/src/ggml-common.h:86-89](). Compile-time `static_assert` statements verify that block struct sizes match expectations [ggml/src/ggml-common.h:185-255]().

| Format | Elements per block (`QK_*`) | Block Struct Name | Layout Details |
|---|---:|---|---|
| `q1_0` | 128 | `block_q1_0` | FP16 delta `d` and sign bits in `qs` [ggml/src/ggml-common.h:180-185]() |
| `q2_0` | 64 | `block_q2_0` | FP16 delta `d` and 2 bits per element in `qs` [ggml/src/ggml-common.h:187-192]() |
| `q4_0` | 32 | `block_q4_0` | FP16 delta `d` and 4-bit nibbles in `qs` [ggml/src/ggml-common.h:194-199]() |
| `q4_1` | 32 | `block_q4_1` | FP16 delta `d`, FP16 minimum `m`, and 4-bit nibbles in `qs` [ggml/src/ggml-common.h:201-212]() |
| `mxfp4` | 32 | `block_mxfp4` | Byte `e` (E8M0) and 4-bit values in `qs` [ggml/src/ggml-common.h:214-219]() |
| `nvfp4` | 64 | `block_nvfp4` | Four 1-byte scales (`d`) per 16-element sub-block, 4-bit values in `qs` [ggml/src/ggml-common.h:221-227]() |
| `q5_0` | 32 | `block_q5_0` | FP16 delta `d`, high bits in `qh`, lower nibbles in `qs` [ggml/src/ggml-common.h:229-235]() |
| `q5_1` | 32 | `block_q5_1` | FP16 `d` and `m`, high bits in `qh`, lower nibbles in `qs` [ggml/src/ggml-common.h:237-249]() |
| `q8_0` | 32 | `block_q8_0` | FP16 delta `d` and signed 8-bit integers in `qs` [ggml/src/ggml-common.h:251-255]() |

Sources: [ggml/src/ggml-common.h:86-255]()

---

## Implementation: Quantization and Dequantization Functions

### Reference CPU Implementations

Reference routines like `quantize_row_q4_0_ref` and `quantize_row_q4_1_ref` provide deterministic conversions between `float` arrays and block formats [ggml/src/ggml-quants.c:110-182](). They compute block absolute maximums or ranges and pack quantized nibbles or bits.

Sources: [ggml/src/ggml-quants.c:37-226]()

### CUDA Dequantization and Tile Loading

CUDA kernels such as `dequantize_block` and tile loading functions like `ggml_cuda_mmq_load_tiles_q1_0` manage block parsing and device memory layout during matrix operations [ggml/src/ggml-cuda/convert.cu:8-41](), [ggml/src/ggml-cuda/mmq-load-tiles.cuh:7-118]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        HostFloat[""Host FP32 Array x""] -->|CPU Reference| CPUBlock[""block_q4_0 Struct""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CPUBlock -->|cudaMemcpy| DeviceBuffer[""const void* vx""]
        DeviceBuffer -->|Kernel Launch| DequantKernel[""dequantize_block<qk, qr, dequantize_kernel, dst_t>()""]
        DequantKernel -->|Invoke| KernelFn[""dequantize_block_q4_0()""]
        KernelFn -->|Cast & Write| GpuOutput[""dst_t* yy""]
    end

    HostFloat --> CPUBlock
    CPUBlock --> DeviceBuffer

    Sources: [ggml/src/ggml-quants.c:110-145](), [ggml/src/ggml-cuda/convert.cu:8-41]()
```
Sources: [ggml/src/ggml-quants.c:110-145](), [ggml/src/ggml-cuda/convert.cu:8-41](), [ggml/src/ggml-cuda/mmq-load-tiles.cuh:7-118]()

### Data Flow: Quantization, Memory Transfer, and Kernel Execution

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Data Flow Pipeline"]
        RawFloat[""Input Weights (float*)""] -->|quantize_row_q4_0_ref| PackedBlock[""block_q4_0""]
        PackedBlock -->|GPU Upload| DeviceMemory[""Device Buffer (vx)""]
        DeviceMemory -->|dequantize_block| CUDAThread[""CUDA Threads (threadIdx.x)""]
        CUDAThread -->|ggml_cuda_cast| DequantizedOutput[""Output Tensor (yy)""]
    end

    Sources: [ggml/src/ggml-quants.c:110-145](), [ggml/src/ggml-cuda/convert.cu:8-110]()
```
Sources: [ggml/src/ggml-quants.c:110-145](), [ggml/src/ggml-cuda/convert.cu:8-110]()

---

## FP8 and FP4 Types in GGML

GGML supports low-precision floating-point types including `ggml_fp8_e4m3_t`, `block_mxfp4`, and `block_nvfp4`.
- **FP8 (`E4M3`)**: Casting helpers such as `ggml_cuda_cast` handle conversion between `ggml_fp8_e4m3_t`, `float`, `half`, and `nv_bfloat16` [ggml/src/ggml-cuda/convert.cuh:35-96]().
- **FP4 Formats (`MXFP4`, `NVFP4`)**: Defined with sub-block scaling factors (`QK_NVFP4_SUB`) for E2M1 packed representations [ggml/src/ggml-common.h:214-227]().

Sources: [ggml/src/ggml-common.h:214-227](), [ggml/src/ggml-cuda/convert.cuh:35-96]()

---

## Vector Dot Products and Dispatch

Vector dot product routines such as `ggml_vec_dot_f32`, `ggml_vec_dot_bf16`, and `ggml_vec_dot_f16` execute optimized SIMD instructions (AVX512, NEON, SVE, RVV) [ggml/src/ggml-cpu/vec.h:70-74](), [ggml/src/ggml-cpu/vec.cpp:11-137](). On GPU backends, dot products like `vec_dot_q4_0_q8_1_impl` combine quantized weights with `q8_1` activations utilizing `dp4a` hardware instructions [ggml/src/ggml-cuda/vecdotq.cuh:118-137]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Computation Dispatch"]
        VectorInput[""Vector Dot Request""] -->|Select Type| CPUVecDot[""ggml_vec_dot_f32 / bf16 / f16""]
        CPUVecDot -->|SIMD Acceleration| SIMDExec[""AVX2 / AVX512 / NEON / SVE / RVV""]
        VectorInput -->|GPU Dispatch| GPUDot[""vec_dot_q4_0_q8_1_impl()""]
        GPUDot -->|DP4A Instruction| GPUDp4a[""ggml_cuda_dp4a()""]
    end

    Sources: [ggml/src/ggml-cpu/vec.h:70-74](), [ggml/src/ggml-cuda/vecdotq.cuh:118-137]()
```
Sources: [ggml/src/ggml-cpu/vec.h:70-74](), [ggml/src/ggml-cpu/vec.cpp:11-137](), [ggml/src/ggml-cuda/vecdotq.cuh:118-137]()

---

## Advanced Quantization: Importance Quantization (IQ) and `imatrix`

Importance Quantization (IQ) utilizes calibration data (`imatrix`) to calculate error sensitivities across weights. Low-bit IQ formats (such as `iq2_xxs`, `iq3_s`, `iq4_nl`) reference importance metrics during quantization to preserve accuracy on salient weights [ggml/src/ggml-quants.c:28-34]().

Sources: [ggml/src/ggml-quants.c:28-34]()

---

## Validation and Benchmarking

Unit tests in `tests/test-quantize-fns.cpp` validate quantization routines against reference implementations. Functions like `total_quantization_error` compute root-mean-square error (RMSE) using `array_rmse`, while `test_vec_dot_f32` verifies inner product precision across varying vector lengths [tests/test-quantize-fns.cpp:38-156]().

```mermaid
graph TD
    SyntheticData[""generate_data()""] -->|Input Floats| QuantTest[""total_quantization_error()""]
    QuantTest -->|from_float / to_float| ArrayRMSE[""array_rmse()""]
    ArrayRMSE -->|Compare Error| AssertCheck[""MAX_QUANTIZATION_TOTAL_ERROR""]

    Sources: [tests/test-quantize-fns.cpp:38-62]()
```
Sources: [tests/test-quantize-fns.cpp:38-156]()

---

## Summary

GGML provides a robust quantization infrastructure combining fixed-size block definitions (`ggml-common.h`), reference CPU quantizers (`ggml-quants.c`), SIMD-accelerated CPU dot products (`vec.cpp`), GPU dequantization and multiplication kernels (`convert.cu`, `vecdotq.cuh`), and comprehensive unit testing (`test-quantize-fns.cpp`).

Sources: [ggml/src/ggml-common.h:180-255](), [ggml/src/ggml-quants.c:37-226](), [ggml/src/ggml-cuda/convert.cu:8-41](), [tests/test-quantize-fns.cpp:38-156]()

---

# Page: GPU and Accelerator Backends

# GPU and Accelerator Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ops.md](docs/ops.md)
- [docs/ops/SYCL.csv](docs/ops/SYCL.csv)
- [docs/ops/Vulkan.csv](docs/ops/Vulkan.csv)
- [ggml/include/ggml-backend.h](ggml/include/ggml-backend.h)
- [ggml/src/ggml-backend-impl.h](ggml/src/ggml-backend-impl.h)
- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [ggml/src/ggml-sycl/backend.hpp](ggml/src/ggml-sycl/backend.hpp)
- [ggml/src/ggml-sycl/binbcast.cpp](ggml/src/ggml-sycl/binbcast.cpp)
- [ggml/src/ggml-sycl/binbcast.hpp](ggml/src/ggml-sycl/binbcast.hpp)
- [ggml/src/ggml-sycl/concat.cpp](ggml/src/ggml-sycl/concat.cpp)
- [ggml/src/ggml-sycl/conv.cpp](ggml/src/ggml-sycl/conv.cpp)
- [ggml/src/ggml-sycl/element_wise.cpp](ggml/src/ggml-sycl/element_wise.cpp)
- [ggml/src/ggml-sycl/element_wise.hpp](ggml/src/ggml-sycl/element_wise.hpp)
- [ggml/src/ggml-sycl/gla.cpp](ggml/src/ggml-sycl/gla.cpp)
- [ggml/src/ggml-sycl/presets.hpp](ggml/src/ggml-sycl/presets.hpp)
- [ggml/src/ggml-sycl/set.cpp](ggml/src/ggml-sycl/set.cpp)
- [ggml/src/ggml-sycl/set.hpp](ggml/src/ggml-sycl/set.hpp)
- [ggml/src/ggml-sycl/tsembd.cpp](ggml/src/ggml-sycl/tsembd.cpp)
- [ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp](ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp)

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

- **HIP, CANN, and Other Backends** — HIP/ROCm, CANN, MUSA, OpenCL, WebGPU, RPC, Hexagon, zDNN/ZenDNN, OpenVINO, VirtGPU, BLAS, ExecuTorch.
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
[ggml/include/ggml-backend.h:23-43](), [ggml/src/ggml-backend-impl.h:17-35](), [ggml/src/ggml-backend.cpp:32-46](), [ggml/include/ggml-rpc.h:17-32]()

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

| Area | Field / Code Entity | File Path & Lines |
| :-------------------- | :--------------------------------------- | :--------------------------------------- |
| Backend Public API | `ggml_backend_buffer_type_t`, `ggml_backend_t` | [ggml/include/ggml-backend.h:1-113]() |
| Backend Internal Interface | `ggml_backend_buffer_type_i`, `ggml_backend_buffer_i` | [ggml/src/ggml-backend-impl.h:1-129]() |
| Backend Implementation Base | `ggml_backend_buft_alloc_buffer_n_default` | [ggml/src/ggml-backend.cpp:1-194]() |
| RPC Header | `ggml_backend_rpc_init` | [ggml/include/ggml-rpc.h:1-35]() |
| Meta Backend Device | `ggml_backend_meta_device_context` | [ggml/src/ggml-backend-meta.cpp:1-167]() |

Sources:  
[ggml/include/ggml-backend.h:1-113](), [ggml/src/ggml-backend-impl.h:1-129](), [ggml/src/ggml-backend.cpp:1-194](), [ggml/include/ggml-rpc.h:1-35](), [ggml/src/ggml-backend-meta.cpp:1-167]()

---

# Page: CUDA Backend (NVIDIA)

# CUDA Backend (NVIDIA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cpu/binary-ops.cpp](ggml/src/ggml-cpu/binary-ops.cpp)
- [ggml/src/ggml-cpu/binary-ops.h](ggml/src/ggml-cpu/binary-ops.h)
- [ggml/src/ggml-cpu/common.h](ggml/src/ggml-cpu/common.h)
- [ggml/src/ggml-cpu/simd-gemm.h](ggml/src/ggml-cpu/simd-gemm.h)
- [ggml/src/ggml-cuda/argsort.cu](ggml/src/ggml-cuda/argsort.cu)
- [ggml/src/ggml-cuda/argsort.cuh](ggml/src/ggml-cuda/argsort.cuh)
- [ggml/src/ggml-cuda/binbcast.cu](ggml/src/ggml-cuda/binbcast.cu)
- [ggml/src/ggml-cuda/binbcast.cuh](ggml/src/ggml-cuda/binbcast.cuh)
- [ggml/src/ggml-cuda/clamp.cu](ggml/src/ggml-cuda/clamp.cu)
- [ggml/src/ggml-cuda/common.cuh](ggml/src/ggml-cuda/common.cuh)
- [ggml/src/ggml-cuda/cp-async.cuh](ggml/src/ggml-cuda/cp-async.cuh)
- [ggml/src/ggml-cuda/cpy-utils.cuh](ggml/src/ggml-cuda/cpy-utils.cuh)
- [ggml/src/ggml-cuda/cpy.cu](ggml/src/ggml-cuda/cpy.cu)
- [ggml/src/ggml-cuda/cpy.cuh](ggml/src/ggml-cuda/cpy.cuh)
- [ggml/src/ggml-cuda/cross-entropy-loss.cu](ggml/src/ggml-cuda/cross-entropy-loss.cu)
- [ggml/src/ggml-cuda/cross-entropy-loss.cuh](ggml/src/ggml-cuda/cross-entropy-loss.cuh)
- [ggml/src/ggml-cuda/fattn-common.cuh](ggml/src/ggml-cuda/fattn-common.cuh)
- [ggml/src/ggml-cuda/fattn-mma-f16.cuh](ggml/src/ggml-cuda/fattn-mma-f16.cuh)
- [ggml/src/ggml-cuda/fattn-tile.cu](ggml/src/ggml-cuda/fattn-tile.cu)
- [ggml/src/ggml-cuda/fattn-tile.cuh](ggml/src/ggml-cuda/fattn-tile.cuh)
- [ggml/src/ggml-cuda/fattn-vec.cuh](ggml/src/ggml-cuda/fattn-vec.cuh)
- [ggml/src/ggml-cuda/fattn.cu](ggml/src/ggml-cuda/fattn.cu)
- [ggml/src/ggml-cuda/gated_delta_net.cu](ggml/src/ggml-cuda/gated_delta_net.cu)
- [ggml/src/ggml-cuda/gated_delta_net.cuh](ggml/src/ggml-cuda/gated_delta_net.cuh)
- [ggml/src/ggml-cuda/ggml-cuda.cu](ggml/src/ggml-cuda/ggml-cuda.cu)
- [ggml/src/ggml-cuda/mma.cuh](ggml/src/ggml-cuda/mma.cuh)
- [ggml/src/ggml-cuda/mmf.cu](ggml/src/ggml-cuda/mmf.cu)
- [ggml/src/ggml-cuda/mmf.cuh](ggml/src/ggml-cuda/mmf.cuh)
- [ggml/src/ggml-cuda/mmid.cu](ggml/src/ggml-cuda/mmid.cu)
- [ggml/src/ggml-cuda/mmid.cuh](ggml/src/ggml-cuda/mmid.cuh)
- [ggml/src/ggml-cuda/mmq-few.cu](ggml/src/ggml-cuda/mmq-few.cu)
- [ggml/src/ggml-cuda/mmq-few.cuh](ggml/src/ggml-cuda/mmq-few.cuh)
- [ggml/src/ggml-cuda/mmq.cu](ggml/src/ggml-cuda/mmq.cu)
- [ggml/src/ggml-cuda/mmq.cuh](ggml/src/ggml-cuda/mmq.cuh)
- [ggml/src/ggml-cuda/mmvf.cu](ggml/src/ggml-cuda/mmvf.cu)
- [ggml/src/ggml-cuda/mmvf.cuh](ggml/src/ggml-cuda/mmvf.cuh)
- [ggml/src/ggml-cuda/mmvq.cu](ggml/src/ggml-cuda/mmvq.cu)
- [ggml/src/ggml-cuda/norm.cu](ggml/src/ggml-cuda/norm.cu)
- [ggml/src/ggml-cuda/norm.cuh](ggml/src/ggml-cuda/norm.cuh)
- [ggml/src/ggml-cuda/out-prod.cu](ggml/src/ggml-cuda/out-prod.cu)
- [ggml/src/ggml-cuda/pad_reflect_1d.cu](ggml/src/ggml-cuda/pad_reflect_1d.cu)
- [ggml/src/ggml-cuda/pad_reflect_1d.cuh](ggml/src/ggml-cuda/pad_reflect_1d.cuh)
- [ggml/src/ggml-cuda/quantize.cu](ggml/src/ggml-cuda/quantize.cu)
- [ggml/src/ggml-cuda/quantize.cuh](ggml/src/ggml-cuda/quantize.cuh)
- [ggml/src/ggml-cuda/set-rows.cu](ggml/src/ggml-cuda/set-rows.cu)
- [ggml/src/ggml-cuda/softmax.cu](ggml/src/ggml-cuda/softmax.cu)
- [ggml/src/ggml-cuda/ssm-conv.cu](ggml/src/ggml-cuda/ssm-conv.cu)
- [ggml/src/ggml-cuda/ssm-conv.cuh](ggml/src/ggml-cuda/ssm-conv.cuh)
- [ggml/src/ggml-cuda/ssm-scan.cu](ggml/src/ggml-cuda/ssm-scan.cu)
- [ggml/src/ggml-cuda/ssm-scan.cuh](ggml/src/ggml-cuda/ssm-scan.cuh)
- [ggml/src/ggml-cuda/template-instances/generate_cu_files.py](ggml/src/ggml-cuda/template-instances/generate_cu_files.py)
- [ggml/src/ggml-cuda/top-k.cu](ggml/src/ggml-cuda/top-k.cu)
- [ggml/src/ggml-cuda/topk-moe.cu](ggml/src/ggml-cuda/topk-moe.cu)
- [ggml/src/ggml-cuda/topk-moe.cuh](ggml/src/ggml-cuda/topk-moe.cuh)
- [ggml/src/ggml-cuda/unary.cu](ggml/src/ggml-cuda/unary.cu)
- [ggml/src/ggml-cuda/unary.cuh](ggml/src/ggml-cuda/unary.cuh)
- [ggml/src/ggml-cuda/vendors/cuda.h](ggml/src/ggml-cuda/vendors/cuda.h)
- [ggml/src/ggml-cuda/vendors/hip.h](ggml/src/ggml-cuda/vendors/hip.h)
- [ggml/src/ggml-cuda/vendors/musa.h](ggml/src/ggml-cuda/vendors/musa.h)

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
    rope["ggml/src/ggml-cuda/rope.cuh"]
    ssm["ggml/src/ggml-cuda/ssm-conv.cuh"]

    ggml_op --> ggml_cuda
    ggml_cuda --> device_map
    device_map --> device_select
    ggml_cuda --> kernel_headers
    kernel_headers --> mmq
    kernel_headers --> fattn
    kernel_headers --> rope
    kernel_headers --> ssm
```

Sources: [ggml/src/ggml-cuda/common.cuh:45-63](), [ggml/src/ggml-cuda/ggml-cuda.cu:1-120]()

Architecture macros define capability thresholds such as `GGML_CUDA_CC_VOLTA` (`700`), `GGML_CUDA_CC_AMPERE` (`800`), `GGML_CUDA_CC_ADA_LOVELACE` (`890`), `GGML_CUDA_CC_HOPPER` (`900`), and `GGML_CUDA_CC_BLACKWELL` (`1200`) [ggml/src/ggml-cuda/common.cuh:51-60](). Device initialization and error propagation are handled via `ggml_cuda_error()` and `ggml_cuda_set_device()` [ggml/src/ggml-cuda/ggml-cuda.cu:110-143](). Additionally, Persistent Device Launch (`GGML_CUDA_USE_PDL`) is enabled when the CUDA runtime version (`CUDART_VERSION`) satisfies requirements on supported platforms [ggml/src/ggml-cuda/common.cuh:120-128]().

Sources: [ggml/src/ggml-cuda/common.cuh:45-138](), [ggml/src/ggml-cuda/ggml-cuda.cu:110-143]()

---

## Matrix Multiplication Kernels

The backend categorizes matrix multiplications into four principal families: `MMQ` (Quantized Matrix-Matrix), `MMF` (Floating-Point Matrix-Matrix), `MMVQ` (Quantized Matrix-Vector), and `MMVF` (Floating-Point Matrix-Vector).

### MMQ: Quantized Matrix-Matrix Multiplication

`ggml_cuda_mul_mat_q()` acts as the entry point for quantized matrix multiplication, dispatching via `ggml_cuda_mul_mat_q_switch_type()` to templated `mul_mat_q_case` implementations across quantization formats including Q4_0, Q4_1, Q8_0, K-quants, IQ variants, MXFP4, and NVFP4 [ggml/src/ggml-cuda/mmq.cu:8-90](), [ggml/src/ggml-cuda/mmq.cu:164-175]().

Shared-memory tiles utilize `block_q8_1_mmq` or `block_fp4_mmq` structures [ggml/src/ggml-cuda/mmq.cuh:31-62](). Quantized activations are stored in `qs`, while scales and partial sums are packed using layouts selected by `mmq_get_q8_1_ds_layout()` [ggml/src/ggml-cuda/mmq.cuh:31-104](). Sram strides are explicitly padded via `ggml_cuda_mmq_get_sram_stride()` to avoid shared memory bank conflicts [ggml/src/ggml-cuda/mmq.cuh:135-158]().

Activation precision defaults to Q8 but can be overridden via `GGML_CUDA_MMQ_PREC` or selected as Q4 for MXFP4/NVFP4 types when Blackwell tensor instructions (`blackwell_mma_available()`) are available [ggml/src/ggml-cuda/mmq.cu:93-132](). Furthermore, specialized helper headers like `mmq-few.cuh` manage few-row GEMM execution paths [ggml/src/ggml-cuda/ggml-cuda.cu:36]().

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

Floating-point matrix-matrix multiplication routines leverage tensor-core MMA primitives defined in `mma.cuh` to multiply matrix tiles A, B, and C with architecture-specific layout configurations [ggml/src/ggml-cuda/mma.cuh:70-100](). Tensor core PTX instructions such as `movmatrix` and `mma.sync` are exposed through strongly-typed tile wrappers [ggml/src/ggml-cuda/mma.cuh:28-40]().

Sources: [ggml/src/ggml-cuda/mma.cuh:1-100]()

### MMVQ: Quantized Matrix-Vector Multiplication

`mmvq.cu` implements quantized matrix-vector multiplication by mapping quantization types to vector-dot routines via `get_vec_dot_q_cuda()` and vector-dot ratios via `get_vdr_mmvq()` [ggml/src/ggml-cuda/mmvq.cu:36-90](). Architecture-specific parameter table IDs (`mmvq_parameter_table_id`) optimize thread block dimensions and unrolling factors for Turing, Ampere, RDNA, and DGX Spark (`__CUDA_ARCH__ == GGML_CUDA_CC_GB10`) [ggml/src/ggml-cuda/mmvq.cu:92-124](). On DGX Spark, conditional L2 cache prefetching is governed by `mmvq_should_prefetch()` [ggml/src/ggml-cuda/mmvq.cu:9-32]().

Sources: [ggml/src/ggml-cuda/mmvq.cu:9-140]()

### MMVF: Floating-Point Matrix-Vector Multiplication

`mmvf.cu` implements floating-point matrix-vector multiplication routines supporting diverse input precisions, multi-token ID handling, and fused activation operations [ggml/src/ggml-cuda/ggml-cuda.cu:37]().

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:37]()

---

## Flash Attention Implementation

Flash Attention optimizations are structured across `fattn.cu`, `fattn-common.cuh`, and architecture-specific template headers like `fattn-mma-f16.cuh`.

### Kernel Configurations and Sparse Masking

`fattn_mma_config` specifies thread counts, target occupancy, sequence batching granularity (`nbatch_fa`), K/V half2 load widths (`nbatch_K2`, `nbatch_V2`), and pipeline stage targets (`nstages_target`) [ggml/src/ggml-cuda/fattn-mma-f16.cuh:10-24](). `ggml_cuda_fattn_mma_get_config_ampere()` returns tuned configurations based on head dimensions (`DKQ`, `DV`) and query counts (`ncols`) [ggml/src/ggml-cuda/fattn-mma-f16.cuh:38-95]().

Sparse flash attention routines utilize `flash_attn_mask_to_sparse_indices()` to dynamically compact attention masks and skip non-contributing K/V rows [ggml/src/ggml-cuda/fattn.cu:13-105](). `ggml_cuda_flash_attn_ext_compact_mask()` launches this index compaction kernel [ggml/src/ggml-cuda/fattn.cu:108-128](), while `ggml_cuda_flash_attn_ext_mma_f16_shall_use_sparse()` determines whether sparse execution paths outperform dense ones based on sequence lengths and tensor dimensions [ggml/src/ggml-cuda/fattn.cu:130-160]().

Sources: [ggml/src/ggml-cuda/fattn.cu:13-160](), [ggml/src/ggml-cuda/fattn-mma-f16.cuh:10-95]()

---

## Copy, Dequantize, RoPE, and SSM Kernels

The CUDA backend implements specialized kernels for non-matmul tensor manipulations:
- **Quantization & Scatter:** `quantize_q8_1`, `quantize_mmq_nvfp4`, and scatter variants in `quantize.cu` handle on-the-fly quantization and scale calculations for MoE/batched architectures [ggml/src/ggml-cuda/quantize.cu:53-187]().
- **Copy and Transpose:** Tensor copy primitives (`cpy.cu`) handle scalar copying (`cpy_scalar`), transpositions via shared memory (`cpy_scalar_transpose`), and dequantization-backed format conversions (`cpy_blck_q8_0_f32`) [ggml/src/ggml-cuda/cpy.cu:14-123]().
- **RoPE and SSM:** Rotary Position Embeddings and State Space Model convolution/scan kernels (`ssm-conv.cuh`, `ssm-scan.cuh`) execute recurrent sequence transformations [ggml/src/ggml-cuda/ggml-cuda.cu:48-56]().

**Diagram: Auxiliary CUDA kernel components**

```mermaid
flowchart LR
    quant["quantize.cu"]
    q8_1["quantize_q8_1"]
    nvfp4["quantize_mmq_nvfp4"]
    cpy["cpy.cu"]
    trans["cpy_scalar_transpose"]

    quant --> q8_1
    quant --> nvfp4
    cpy --> trans
```

Sources: [ggml/src/ggml-cuda/quantize.cu:53-187](), [ggml/src/ggml-cuda/cpy.cu:44-98]()

---

## Architecture Configurations and Optimizations

### Compute Capabilities and Synchronization

`common.cuh` defines target architectures ranging from Pascal (`600`) through Blackwell (`1200`), DGX Spark (`1210`), and Rubin (`1300`), as well as AMD CDNA/RDNA variants and Moore Threads devices [ggml/src/ggml-cuda/common.cuh:50-116](). Warp synchronization relies on `ggml_cuda_syncwarp()` [ggml/src/ggml-cuda/common.cuh:132-136](), while L2 cache prefetching is supported via `ggml_cuda_prefetch_l2()` [ggml/src/ggml-cuda/common.cuh:138-142]().

Sources: [ggml/src/ggml-cuda/common.cuh:50-142]()

---

# Page: Metal Backend (Apple)

# Metal Backend (Apple)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-metal/CMakeLists.txt](ggml/src/ggml-metal/CMakeLists.txt)
- [ggml/src/ggml-metal/ggml-metal-common.cpp](ggml/src/ggml-metal/ggml-metal-common.cpp)
- [ggml/src/ggml-metal/ggml-metal-common.h](ggml/src/ggml-metal/ggml-metal-common.h)
- [ggml/src/ggml-metal/ggml-metal-context.m](ggml/src/ggml-metal/ggml-metal-context.m)
- [ggml/src/ggml-metal/ggml-metal-device.cpp](ggml/src/ggml-metal/ggml-metal-device.cpp)
- [ggml/src/ggml-metal/ggml-metal-device.h](ggml/src/ggml-metal/ggml-metal-device.h)
- [ggml/src/ggml-metal/ggml-metal-device.m](ggml/src/ggml-metal/ggml-metal-device.m)
- [ggml/src/ggml-metal/ggml-metal-impl.h](ggml/src/ggml-metal/ggml-metal-impl.h)
- [ggml/src/ggml-metal/ggml-metal-ops.cpp](ggml/src/ggml-metal/ggml-metal-ops.cpp)
- [ggml/src/ggml-metal/ggml-metal-ops.h](ggml/src/ggml-metal/ggml-metal-ops.h)
- [ggml/src/ggml-metal/ggml-metal-tuning.cpp](ggml/src/ggml-metal/ggml-metal-tuning.cpp)
- [ggml/src/ggml-metal/ggml-metal-tuning.h](ggml/src/ggml-metal/ggml-metal-tuning.h)
- [ggml/src/ggml-metal/ggml-metal.cpp](ggml/src/ggml-metal/ggml-metal.cpp)
- [ggml/src/ggml-metal/kernels/common.h](ggml/src/ggml-metal/kernels/common.h)
- [ggml/src/ggml-metal/kernels/conv.metal](ggml/src/ggml-metal/kernels/conv.metal)
- [ggml/src/ggml-metal/kernels/dequantize.h](ggml/src/ggml-metal/kernels/dequantize.h)
- [ggml/src/ggml-metal/kernels/misc.metal](ggml/src/ggml-metal/kernels/misc.metal)
- [ggml/src/ggml-metal/kernels/mul_mm.metal](ggml/src/ggml-metal/kernels/mul_mm.metal)
- [ggml/src/ggml-metal/kernels/pool.metal](ggml/src/ggml-metal/kernels/pool.metal)
- [tools/tuning/README.md](tools/tuning/README.md)

</details>



## Purpose and Scope

This page describes the Metal backend located in `ggml/src/ggml-metal/`: its device and shader-library abstractions, tensor buffers, residency sets, graph-operation encoding, pipeline selection, function constants, and tuning parameters. The backend bridges GGML graph execution to Apple’s Metal API and Metal Shading Language (MSL) kernels.

Sources: [ggml/src/ggml-metal/ggml-metal.cpp:1-16](), [ggml/src/ggml-metal/ggml-metal-context.m:1-13](), [ggml/src/ggml-metal/CMakeLists.txt:1-22]()

## Architecture Overview

The implementation is partitioned across backend registration and buffer interfaces (`ggml_backend_metal_buffer_shared_i`, `ggml_backend_metal_buffer_private_i`), a graph-execution context (`struct ggml_metal`), device and library management (`ggml_metal_device_t`, `ggml_metal_library_t`), and operation encoders (`ggml_metal_op`). Graph execution coordinates through `ggml_metal_graph_compute`, while `ggml_metal_op_encode_impl` filters and dispatches individual graph nodes.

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

Sources: [ggml/src/ggml-metal/ggml-metal.cpp:25-29](), [ggml/src/ggml-metal/ggml-metal.cpp:121-136](), [ggml/src/ggml-metal/ggml-metal-context.m:27-85](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:34-67](), [ggml/src/ggml-metal/ggml-metal-device.h:98-108]()

## Metal Devices and Library Management

### Device Abstraction

`ggml_metal_device_t` is an opaque pointer to `struct ggml_metal_device`. The device layer supplies the native Metal device (`id<MTLDevice>`), command queue (`id<MTLCommandQueue>`), compiled library (`ggml_metal_library_t`), and device properties. 

`ggml_metal_device_get(int device, int n_devices)` manages device instances within a static vector of owning `unique_ptr` structures [ggml/src/ggml-metal/ggml-metal-device.cpp:14-27](). The backend supports overriding the device count via the `GGML_METAL_DEVICES` environment variable [ggml/src/ggml-metal/ggml-metal.cpp:15-20]().

**Diagram: Metal Device and Library Initialization**

```mermaid
graph TD
    subgraph "Natural Language Space"
        DeviceSelection["Metal Device Selection"]
        LibraryCompilation["MSL Kernel Compilation"]
    end
    subgraph "Code Entity Space"
        GetDev["ggml_metal_device_init in ggml-metal-device.m"]
        InitLib["ggml_metal_library_init in ggml-metal-device.m"]
        BuildIdx["ggml_metal_library_build_index in ggml-metal-device.m"]
        Embed["GGML_METAL_EMBED_LIBRARY in CMakeLists.txt"]
    end
    DeviceSelection --> GetDev
    LibraryCompilation --> InitLib
    InitLib --> BuildIdx
    Embed --> BuildIdx
```

Sources: [ggml/src/ggml-metal/ggml-metal.cpp:15-20](), [ggml/src/ggml-metal/ggml-metal-device.cpp:14-27](), [ggml/src/ggml-metal/ggml-metal-device.m:188-198](), [ggml/src/ggml-metal/CMakeLists.txt:78-145]()

### Metal Libraries and MSL Kernel Sources

`struct ggml_metal_library` manages compiled `MTLLibrary` objects across multiple kinds defined by the `GGML_METAL_LIBS` macro [ggml/src/ggml-metal/ggml-metal-device.m:112-184](). These include sub-libraries for Flash Attention (`fa_f16`, `fa_q4_0`, etc.), matrix multiplication (`mul_mv`, `mul_mm`, `mul_mv_mma`), normalization (`norm`), softmax (`softmax`), and miscellaneous operations (`misc`).

`ggml_metal_library_build_index` inspects each compiled library's public function names via `[MTLLibrary functionNames]` to build an internal routing dictionary (`fn_to_lib`) [ggml/src/ggml-metal/ggml-metal-device.m:188-198](). 

During the CMake build step, when `GGML_METAL_EMBED_LIBRARY` is enabled, source files under `kernels/` are combined with shared headers (`kernels/common.h`, `ggml-common.h`, `ggml-metal-impl.h`) and embedded directly into the binary via assembly directives (`.incbin`) [ggml/src/ggml-metal/CMakeLists.txt:78-145](). Otherwise, the compiler copies header files and source files to the runtime directory [ggml/src/ggml-metal/CMakeLists.txt:146-153]().

Sources: [ggml/src/ggml-metal/ggml-metal-device.m:107-198](), [ggml/src/ggml-metal/CMakeLists.txt:28-153]()

## Buffer and Residency Management

### Tensor Buffers

`ggml_metal_buffer_id` pairs a Metal buffer handle (`id<MTLBuffer>`) with a byte offset [ggml/src/ggml-metal/ggml-metal-device.h:9-12](). Operation encoding retrieves buffer identities via `ggml_metal_get_buffer_id`, which handles tensor views by resolving to `view_src->buffer` before querying `ggml_metal_buffer_get_id` [ggml/src/ggml-metal/ggml-metal-ops.cpp:22-32]().

The backend implements separate buffer interfaces for shared storage and private storage via `ggml_backend_metal_buffer_shared_i` and `ggml_backend_metal_buffer_private_i` [ggml/src/ggml-metal/ggml-metal.cpp:121-136](). Both provide hooks for clearing, memset, setting/getting tensor data, and copying across buffers.

### Residency-set Availability

Residency sets are conditionally compiled in `ggml-metal-device.m` when targeting modern OS versions (macOS >= 15.0, iOS/tvOS >= 18.0, and visionOS >= 2.0) using `GGML_METAL_HAS_RESIDENCY_SETS` [ggml/src/ggml-metal/ggml-metal-device.m:19-25]().

Sources: [ggml/src/ggml-metal/ggml-metal-device.h:9-12](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:22-32](), [ggml/src/ggml-metal/ggml-metal.cpp:31-136](), [ggml/src/ggml-metal/ggml-metal-device.m:15-25]()

## Kernel Pipeline Compilation and Caching

### Pipeline Cache and Lookup

`ggml_metal_pipeline` wraps `id<MTLComputePipelineState>` [ggml/src/ggml-metal/ggml-metal-device.m:79-82](). `ggml_metal_pipelines` maintains an `unordered_map` container storing compiled pipelines keyed by string names [ggml/src/ggml-metal/ggml-metal-device.cpp:30-32]().

Helper functions such as `ggml_metal_library_get_pipeline_cpy` and `ggml_metal_library_get_pipeline_pool_1d` construct specialized pipeline names based on operand data types and configurations, checking the cache before triggering compilation [ggml/src/ggml-metal/ggml-metal-device.cpp:85-123]().

The `ggml_metal_pipeline_with_params` structure bundles the pipeline with execution parameters including threadgroup size (`nsg`), row blocks (`nr1`, `nr0`), threadgroup memory size (`smem`), and capability flags (`c4`, `cnt`) [ggml/src/ggml-metal/ggml-metal-device.h:47-61]().

### Function Constants and Specialization

`ggml_metal_cv_t` wraps `MTLFunctionConstantValues`, allowing binding of 16-bit integers, 32-bit integers, and booleans to MSL function constants [ggml/src/ggml-metal/ggml-metal-device.m:46-73](). Constant indices are mapped via offsets defined in `ggml-metal-impl.h` (e.g., `FC_MUL_MM` at index 700, `FC_ROPE` at 800, `FC_FLASH_ATTN_EXT` at 300) [ggml/src/ggml-metal/ggml-metal-impl.h:105-132]().

Sources: [ggml/src/ggml-metal/ggml-metal-device.m:42-97](), [ggml/src/ggml-metal/ggml-metal-device.cpp:30-148](), [ggml/src/ggml-metal/ggml-metal-device.h:20-61](), [ggml/src/ggml-metal/ggml-metal-impl.h:105-132](), [ggml/src/ggml-metal/kernels/mul_mm.metal:4-10]()

## Operation Encoding Pipeline and Concurrency

### Graph Nodes to Metal Commands

`ggml_metal_op_init` initializes an operation context (`struct ggml_metal_op`) over a graph segment [ggml/src/ggml-metal/ggml-metal-ops.cpp:34-67](). It filters out empty nodes and sets up the command encoder.

`ggml_metal_op_encode_impl` iterates through graph nodes, skipping no-op structural operations (`GGML_OP_RESHAPE`, `GGML_OP_VIEW`, `GGML_OP_TRANSPOSE`, `GGML_OP_PERMUTE`) and dispatching compute nodes to operation-specific handlers [ggml/src/ggml-metal/ggml-metal-ops.cpp:187-220]().

**Diagram: Operation Encoding and Pipeline Dispatch**

```mermaid
graph TD
    subgraph "Natural Language Space"
        GraphProcessing["Graph Node Processing"]
        PipelineResolution["Pipeline Selection & Dispatch"]
    end
    subgraph "Code Entity Space"
        OpInit["ggml_metal_op_init in ggml-metal-ops.cpp"]
        EncodeImpl["ggml_metal_op_encode_impl in ggml-metal-ops.cpp"]
        GetPipe["ggml_metal_library_get_pipeline in ggml-metal-device.cpp"]
        Dispatch["ggml_metal_encoder_dispatch_threadgroups in ggml-metal-device.m"]
        MulMmKernel["kernel_mul_mm in kernels/mul_mm.metal"]
    end
    GraphProcessing --> OpInit
    OpInit --> EncodeImpl
    EncodeImpl --> GetPipe
    GetPipe --> Dispatch
    Dispatch --> MulMmKernel
```

Sources: [ggml/src/ggml-metal/ggml-metal-ops.cpp:34-149](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:187-220](), [ggml/src/ggml-metal/ggml-metal-ops.h:13-112]()

### Concurrency and Memory Range Tracking

The operation context uses `ggml_mem_ranges` to track read/write intervals across buffers, inserting memory barriers (`ggml_metal_encoder_memory_barrier`) when conflicting access patterns are detected between nodes [ggml/src/ggml-metal/ggml-metal-ops.cpp:159-185](). 

Fusion optimization is managed via `ggml_metal_fusion_info`, querying consecutive operation patterns using `ggml_metal_fusion_next` before encoder dispatch [ggml/src/ggml-metal/ggml-metal-ops.cpp:84-101]().

Sources: [ggml/src/ggml-metal/ggml-metal-ops.cpp:84-101](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:159-185](), [ggml/src/ggml-metal/ggml-metal-common.cpp:160-184]()

## MSL Kernels and Matrix-Multiplication Dispatch

The MSL kernel suite contains specialized shaders for operations including matrix multiplication (`mul_mm.metal`, `mul_mv.metal`), flash attention (`fa_f16.metal`, `fa_q4_0.metal`), and normalization (`norm.metal`) [ggml/src/ggml-metal/CMakeLists.txt:39-76]().

For `GGML_OP_MUL_MAT`, `ggml_metal_op_mul_mat_use_mm` determines whether to route through cooperative matrix multiplication (`kernel_mul_mm`) based on data layout, transpose flags, and minimum dimension constraints (`ne00 >= 32`, `ne11 > 8`) [ggml/src/ggml-metal/ggml-metal-common.cpp:35-42]().

`kernel_mul_mm` uses Metal cooperative tensors (`mpp::tensor_ops::matmul2d`), staging dequantized `A` blocks into threadgroup memory and computing tile-matrix products against device buffer `B` [ggml/src/ggml-metal/kernels/mul_mm.metal:51-146]().

Sources: [ggml/src/ggml-metal/CMakeLists.txt:39-76](), [ggml/src/ggml-metal/ggml-metal-common.cpp:35-42](), [ggml/src/ggml-metal/kernels/mul_mm.metal:13-146]()

## Performance Tuning and Kernel Parameter Selection

The tuning module (`ggml-metal-tuning.cpp`) defines dimension buckets (`FA_VEC_NE11_BUCKETS`, `FA_VEC_NE01_BUCKETS`) and lookup logic (`fa_vec_baseline_ne`, `fa_vec_baseline_cfg`) to select optimal threadgroup block sizes for Flash Attention vector kernels [ggml/src/ggml-metal/ggml-metal-tuning.cpp:9-69]().

`fa_vec_tuned_table` contains pre-tuned configuration parameters keyed by Apple GPU family generation (e.g., Apple7 for M1 series), tensor data types, and dimension buckets [ggml/src/ggml-metal/ggml-metal-tuning.cpp:71-159]().

Sources: [ggml/src/ggml-metal/ggml-metal-tuning.cpp:9-159]()

## Runtime Context and Graph Submission

`struct ggml_metal` controls graph execution state, command queue dispatch, event synchronization (`ev_cpy`, `ev_sync`), and buffer reference retention for asynchronous operations [ggml/src/ggml-metal/ggml-metal-context.m:27-85]().

`ggml_metal_init` initializes the Metal context, instantiating command queues, loading or compiling the MSL library, and parsing environment overrides such as `GGML_METAL_CONCURRENCY_DISABLE`, `GGML_METAL_GRAPH_DEBUG`, and `GGML_METAL_CAPTURE_COMPUTE` [ggml/src/ggml-metal/ggml-metal-context.m:87-191]().

Sources: [ggml/src/ggml-metal/ggml-metal-context.m:20-191]()

## Key Data Structures

| Structure Name | Purpose / Role | Source Location |
| -------------- | -------------- | --------------- |
| `ggml_metal_device` | Opaque device descriptor handling native `MTLDevice` and queues. | [ggml/src/ggml-metal/ggml-metal-device.h:14-14]() |
| `ggml_metal_library` | Manages compiled `MTLLibrary` instances and function routing. | [ggml/src/ggml-metal/ggml-metal-device.m:163-184]() |
| `ggml_metal_pipeline_with_params` | Bundles `MTLComputePipelineState` with execution parameters (`nsg`, `smem`). | [ggml/src/ggml-metal/ggml-metal-device.h:47-61]() |
| `ggml_metal_op` | Manages node filtering, fusion lookup, and command encoding for graph segments. | [ggml/src/ggml-metal/ggml-metal-ops.cpp:34-125]() |
| `ggml_metal` | Runtime execution context managing command buffers, events, and queues. | [ggml/src/ggml-metal/ggml-metal-context.m:27-85]() |

Sources: [ggml/src/ggml-metal/ggml-metal-device.h:14-61](), [ggml/src/ggml-metal/ggml-metal-device.m:163-184](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:34-125](), [ggml/src/ggml-metal/ggml-metal-context.m:27-85]()

## Summary

The Metal backend integrates GGML tensor operations with Apple Silicon hardware via Metal command encoders, compiled MSL shader libraries, and cooperative threadgroup execution. It incorporates dynamic pipeline compilation, function constant specialization, memory range validation, and automated performance tuning for matrix multiplication and attention kernels.

Sources: [ggml/src/ggml-metal/ggml-metal.cpp:1-16](), [ggml/src/ggml-metal/ggml-metal-device.m:1-25](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:34-67](), [ggml/src/ggml-metal/ggml-metal-context.m:27-85]()

---

# Page: Vulkan Backend (Cross-Platform)

# Vulkan Backend (Cross-Platform)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/im2col.cu](ggml/src/ggml-cuda/im2col.cu)
- [ggml/src/ggml-cuda/lightning-indexer.cu](ggml/src/ggml-cuda/lightning-indexer.cu)
- [ggml/src/ggml-cuda/lightning-indexer.cuh](ggml/src/ggml-cuda/lightning-indexer.cuh)
- [ggml/src/ggml-et/ggml-et-ops.cpp](ggml/src/ggml-et/ggml-et-ops.cpp)
- [ggml/src/ggml-metal/kernels/fa_aux.metal](ggml/src/ggml-metal/kernels/fa_aux.metal)
- [ggml/src/ggml-vulkan/CMakeLists.txt](ggml/src/ggml-vulkan/CMakeLists.txt)
- [ggml/src/ggml-vulkan/ggml-vulkan-comm.cpp](ggml/src/ggml-vulkan/ggml-vulkan-comm.cpp)
- [ggml/src/ggml-vulkan/ggml-vulkan-common.h](ggml/src/ggml-vulkan/ggml-vulkan-common.h)
- [ggml/src/ggml-vulkan/ggml-vulkan-debug.cpp](ggml/src/ggml-vulkan/ggml-vulkan-debug.cpp)
- [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h](ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h)
- [ggml/src/ggml-vulkan/ggml-vulkan-types.h](ggml/src/ggml-vulkan/ggml-vulkan-types.h)
- [ggml/src/ggml-vulkan/ggml-vulkan.cpp](ggml/src/ggml-vulkan/ggml-vulkan.cpp)
- [ggml/src/ggml-vulkan/vulkan-shaders/CMakeLists.txt](ggml/src/ggml-vulkan/vulkan-shaders/CMakeLists.txt)
- [ggml/src/ggml-vulkan/vulkan-shaders/conv2d_mm.comp](ggml/src/ggml-vulkan/vulkan-shaders/conv2d_mm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/conv3d_mm.comp](ggml/src/ggml-vulkan/vulkan-shaders/conv3d_mm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/copy_from_quant.comp](ggml/src/ggml-vulkan/vulkan-shaders/copy_from_quant.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/copy_to_quant.comp](ggml/src/ggml-vulkan/vulkan-shaders/copy_to_quant.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/count_experts.comp](ggml/src/ggml-vulkan/vulkan-shaders/count_experts.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs_cm2.glsl](ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs_cm2.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/diag.comp](ggml/src/ggml-vulkan/vulkan-shaders/diag.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/fa_types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/fa_types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/feature-tests/coopmat_maintenance1.comp](ggml/src/ggml-vulkan/vulkan-shaders/feature-tests/coopmat_maintenance1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/gated_delta_net.comp](ggml/src/ggml-vulkan/vulkan-shaders/gated_delta_net.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/gated_delta_net_cm.comp](ggml/src/ggml-vulkan/vulkan-shaders/gated_delta_net_cm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/gated_delta_net_cm2.comp](ggml/src/ggml-vulkan/vulkan-shaders/gated_delta_net_cm2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/generic_binary_head.glsl](ggml/src/ggml-vulkan/vulkan-shaders/generic_binary_head.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/generic_unary_head.glsl](ggml/src/ggml-vulkan/vulkan-shaders/generic_unary_head.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/get_rows_quant.comp](ggml/src/ggml-vulkan/vulkan-shaders/get_rows_quant.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl](ggml/src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/glu_head.glsl](ggml/src/ggml-vulkan/vulkan-shaders/glu_head.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/glu_main.glsl](ggml/src/ggml-vulkan/vulkan-shaders/glu_main.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/im2col.comp](ggml/src/ggml-vulkan/vulkan-shaders/im2col.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/im2col_3d.comp](ggml/src/ggml-vulkan/vulkan-shaders/im2col_3d.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl](ggml/src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp](ggml/src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/log.comp](ggml/src/ggml-vulkan/vulkan-shaders/log.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_stream_k_fixup.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_stream_k_fixup.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_id_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_id_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_cm1.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_cm1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_shmem_types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_shmem_types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/rms_norm.comp](ggml/src/ggml-vulkan/vulkan-shaders/rms_norm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rms_norm_partials.comp](ggml/src/ggml-vulkan/vulkan-shaders/rms_norm_partials.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/rope_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_head.glsl](ggml/src/ggml-vulkan/vulkan-shaders/rope_head.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_multi.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_multi.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_neox.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_neox.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_norm.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_norm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_params.glsl](ggml/src/ggml-vulkan/vulkan-shaders/rope_params.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_vision.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_vision.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/tri.comp](ggml/src/ggml-vulkan/vulkan-shaders/tri.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/utils.glsl](ggml/src/ggml-vulkan/vulkan-shaders/utils.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp](ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp)
- [tests/test-backend-ops.cpp](tests/test-backend-ops.cpp)

</details>



## Purpose and Scope

The Vulkan backend provides GGML with a Vulkan compute runtime utilizing storage buffers, GLSL compute shaders, cooperative matrices (`coopmat`), and specialized Flash Attention pipelines. This page covers runtime interfaces, vendor-specific architecture detection, CMake shader extension checks, `vulkan-shaders-gen.cpp` compilation pipelines, cooperative matrix matrix-multiplication shaders (`mul_mm.comp`, `mul_mm_cm2.comp`), Flash Attention implementations (`flash_attn.comp`, `flash_attn_cm1.comp`, `flash_attn_cm2.comp`), push constant definitions, and debugging or validation tooling. [ggml/src/ggml-vulkan/ggml-vulkan-common.h:20-42](), [ggml/src/ggml-vulkan/CMakeLists.txt:43-134](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-48]()

Sources: [ggml/src/ggml-vulkan/ggml-vulkan-common.h:20-42](), [ggml/src/ggml-vulkan/CMakeLists.txt:43-134](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-48]()

---

## Architecture Overview

The Vulkan backend integrates runtime management, dynamic dispatch via Vulkan-Hpp, buffer allocation, shader compilation, and specialized compute pipelines. The buffer interface is defined in `ggml-vulkan-buffers.cpp`, while shared headers handle queue management, buffer transfers, and pipeline states. [ggml/src/ggml-vulkan/ggml-vulkan-common.h:20-90](), [ggml/src/ggml-vulkan/ggml-vulkan-types.h:12-26]()

### Vulkan Backend Component Architecture

```mermaid
graph TB
    subgraph "ggml_backend_vk_context"
        COMMON["ggml-vulkan-common.h"]
        INIT["ggml_vk_init"]
        DEVICE["ggml_vk_get_device"]
        SHADER["ggml_vk_load_shaders"]
        SUBMIT["ggml_vk_submit"]
        BUFFER["ggml_vk_create_buffer_check"]
    end

    subgraph "ggml-vulkan.cpp"
        IMPL["ggml-vulkan.cpp"]
        ARCH["get_device_architecture"]
        FA_TUNING["get_fa_tuning_params"]
    end

    subgraph "ShaderGeneration"
        GEN["vulkan-shaders-gen.cpp"]
        CMAKELIST["CMakeLists.txt"]
        GLSL["vulkan-shaders/*.comp"]
        SPIRV["SPIR-V"]
    end

    COMMON --> INIT
    COMMON --> DEVICE
    COMMON --> SHADER
    COMMON --> SUBMIT
    COMMON --> BUFFER
    IMPL --> ARCH
    IMPL --> FA_TUNING
    CMAKELIST --> GEN
    GEN --> GLSL
    GLSL --> SPIRV
```

Sources: [ggml/src/ggml-vulkan/ggml-vulkan-common.h:20-90](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:3-14](), [ggml/src/ggml-vulkan/CMakeLists.txt:43-134](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-48]()

---

## Device Management & Architecture Detection

### GPU Architecture and Vendor Identification (`get_device_architecture`)

`get_device_architecture()` queries `vk::PhysicalDeviceProperties`, inspects vendor IDs (`VK_VENDOR_ID_AMD`, `VK_VENDOR_ID_INTEL`, `VK_VENDOR_ID_NVIDIA`, `VK_VENDOR_ID_QUALCOMM`), and checks extension properties and chained `PhysicalDeviceProperties2` structures to determine specific hardware capabilities. [ggml/src/ggml-vulkan/ggml-vulkan.cpp:3-144]()

| Vendor | Detection Criteria & Extensions | Architectural Classification |
|---|---|---|
| **AMD** | `VK_AMD_shader_core_properties`, `VK_KHR_shader_integer_dot_product`, `VK_EXT_subgroup_size_control`, subgroup min/max sizes, and float8 extensions. [ggml/src/ggml-vulkan/ggml-vulkan.cpp:6-55]() | `AMD_GCN`, `AMD_RDNA1`, `AMD_RDNA2`, `AMD_RDNA3`, `AMD_RDNA4`, `OTHER` |
| **Intel** | `VK_EXT_subgroup_size_control`, `VK_KHR_shader_integer_dot_product`, and subgroup minimum size (16 for Xe2, 8 for Xe1). [ggml/src/ggml-vulkan/ggml-vulkan.cpp:57-92]() | `INTEL_XE1`, `INTEL_XE2`, `OTHER` |
| **NVIDIA** | `VK_KHR_cooperative_matrix` presence, alongside `VK_NV_shader_sm_builtins` and warp count per SM (`shaderWarpsPerSM == 32` for Turing). [ggml/src/ggml-vulkan/ggml-vulkan.cpp:93-124]() | `NVIDIA_PRE_TURING`, `NVIDIA_TURING` (and newer) |
| **Qualcomm** | `VK_KHR_cooperative_matrix` and `VK_QCOM_cooperative_matrix_conversion`. [ggml/src/ggml-vulkan/ggml-vulkan.cpp:125-141]() | `QUALCOMM_ADRENO` |

Sources: [ggml/src/ggml-vulkan/ggml-vulkan.cpp:3-144]()

### Device Architecture to Code Entity Mapping

```mermaid
graph LR
    DEVICE["vk::PhysicalDevice"] --> ARCH["get_device_architecture"]
    
    ARCH --> AMD["vendorID == VK_VENDOR_ID_AMD"]
    ARCH --> INTEL["vendorID == VK_VENDOR_ID_INTEL"]
    ARCH --> NV["vendorID == VK_VENDOR_ID_NVIDIA"]
    ARCH --> QCOM["vendorID == VK_VENDOR_ID_QUALCOMM"]

    AMD --> RDNA3["vk_device_architecture::AMD_RDNA3"]
    INTEL --> XE2["vk_device_architecture::INTEL_XE2"]
    NV --> TURING["vk_device_architecture::NVIDIA_TURING"]
    QCOM --> ADRENO["vk_device_architecture::QUALCOMM_ADRENO"]
```

Sources: [ggml/src/ggml-vulkan/ggml-vulkan.cpp:3-144]()

---

## Pipeline System and Shader Compilation

### Shader Extension Testing in CMake

The build system runs `test_shader_extension_support()` via CMake to test GLSL extension availability against `glslc` before compiling shaders, configuring compile definitions such as `GGML_VULKAN_COOPMAT_GLSLC_SUPPORT`, `GGML_VULKAN_INTEGER_DOT_GLSLC_SUPPORT`, and `GGML_VULKAN_BFLOAT16_GLSLC_SUPPORT`. [ggml/src/ggml-vulkan/CMakeLists.txt:43-134]()

### Shader Generation Pipeline (`vulkan-shaders-gen.cpp`)

`vulkan-shaders-gen.cpp` compiles GLSL compute shaders into SPIR-V headers (`ggml-vulkan-shaders.hpp`). It supports asynchronous subprocess execution with bounded concurrency (`ASYNCIO_CONCURRENCY` set to 64) and tracks compilation failures via `compile_failed` to prevent partial or broken builds. [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-193]()

Sources: [ggml/src/ggml-vulkan/CMakeLists.txt:43-134](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-193]()

---

## Cooperative Matrix (Coopmat) and Matrix Multiplication Shaders

The Vulkan backend features specialized matrix multiplication shaders supporting both standard matrix multiplication (`mul_mm.comp`) and advanced cooperative matrix paths (`mul_mm_cm2.comp`). 

- **`mul_mm.comp`**: Handles general matrix multiplication with support for block quantization formats (e.g. `GGML_TYPE_Q4_0`, `GGML_TYPE_Q8_0`, `GGML_TYPE_Q2_K`, etc.), push constants for matrix sizes and strides, and subgroup instructions. [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:30-175]()
- **`mul_mm_cm2.comp`**: Leverages cooperative matrix extensions (`GL_KHR_cooperative_matrix`, `GL_NV_cooperative_matrix2`, `VK_NV_cooperative_matrix_decode_vector`) for high-performance tensor core acceleration on supported hardware. It defines specializations for quantization types (`MmTypeA`), block sizes, and stream-K execution. [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:12-110]()

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:30-175](), [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:12-110]()

---

## Flash Attention Shaders

Flash Attention is implemented across multiple compute shaders tailored for prefill and decode stages, with cooperative matrix optimizations:

- **`flash_attn_prefill.comp`**: Handles attention prefill computations, managing Q, K, V, and mask buffers with workgroup tiling and optional Q8_0/Q4_0 quantization compression of keys/queries. [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp:13-149]()
- **`flash_attn_cm1.comp` & `flash_attn_cm2.comp`**: Implement cooperative matrix-accelerated Flash Attention (`GL_KHR_cooperative_matrix`, `GL_NV_cooperative_matrix2`), utilizing buffer references (`buffer_reference`), vectorized 16-bit types (`f16vec4`), and specialized dequantization callbacks for quantized K/V caches. [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:1-90](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:1-128]()

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp:13-149](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:1-90](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:1-128]()

---

## Operation Shaders and Push Constants

### Push Constant Structures

`ggml-vulkan-push-constants.h` defines compact structures passed to shaders via push constants (strictly bounded to $\le 128$ bytes):
- `vk_mat_mat_push_constants`: Matrix multiplication dimensions (`M`, `N`, `K`), strides, batch strides, and split-K metadata. [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:8-27]()
- `vk_flash_attn_push_constants`: Flash attention sequence lengths, head counts, scales, biases, soft-capping parameters, and GQA ratios. [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:114-153]()
- `vk_op_push_constants`: General elementwise/reduction operation parameters (`KX`, `KY`, `param1` through `param4`). [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:183-190]()

Sources: [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:8-27](), [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:114-153](), [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:183-190]()

---

## Debugging and Validation

The Vulkan backend includes runtime debugging facilities declared in `ggml-vulkan-common.h`, such as memory logging (`vk_memory_logger_enabled`), performance profiling (`vk_perf_logger_enabled`), synchronization logging, and device fault analysis via `ggml_vk_print_device_fault_info()`. When `GGML_VULKAN_RUN_TESTS` or `GGML_VULKAN_CHECK_RESULTS` is enabled in CMake, the backend integrates CPU reference computation via `ggml-cpu` to validate compute correctness across backends. [ggml/src/ggml-vulkan/ggml-vulkan-common.h:8-18](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:149-154](), [ggml/src/ggml-vulkan/CMakeLists.txt:143-171]()

Sources: [ggml/src/ggml-vulkan/ggml-vulkan-common.h:8-18](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:149-154](), [ggml/src/ggml-vulkan/CMakeLists.txt:143-171]()

---

# Page: SYCL Backend (Intel)

# SYCL Backend (Intel)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/backend/SYCL.md](docs/backend/SYCL.md)
- [ggml/src/ggml-metal/kernels/quantize.h](ggml/src/ggml-metal/kernels/quantize.h)
- [ggml/src/ggml-sycl/CMakeLists.txt](ggml/src/ggml-sycl/CMakeLists.txt)
- [ggml/src/ggml-sycl/common.cpp](ggml/src/ggml-sycl/common.cpp)
- [ggml/src/ggml-sycl/common.hpp](ggml/src/ggml-sycl/common.hpp)
- [ggml/src/ggml-sycl/convert.cpp](ggml/src/ggml-sycl/convert.cpp)
- [ggml/src/ggml-sycl/cpy.cpp](ggml/src/ggml-sycl/cpy.cpp)
- [ggml/src/ggml-sycl/cpy.hpp](ggml/src/ggml-sycl/cpy.hpp)
- [ggml/src/ggml-sycl/dequantize.hpp](ggml/src/ggml-sycl/dequantize.hpp)
- [ggml/src/ggml-sycl/dmmv.cpp](ggml/src/ggml-sycl/dmmv.cpp)
- [ggml/src/ggml-sycl/dpct/helper.hpp](ggml/src/ggml-sycl/dpct/helper.hpp)
- [ggml/src/ggml-sycl/esimd.hpp](ggml/src/ggml-sycl/esimd.hpp)
- [ggml/src/ggml-sycl/fattn-mkl.cpp](ggml/src/ggml-sycl/fattn-mkl.cpp)
- [ggml/src/ggml-sycl/fattn-onednn.cpp](ggml/src/ggml-sycl/fattn-onednn.cpp)
- [ggml/src/ggml-sycl/fattn-onednn.hpp](ggml/src/ggml-sycl/fattn-onednn.hpp)
- [ggml/src/ggml-sycl/fattn-sparse.cpp](ggml/src/ggml-sycl/fattn-sparse.cpp)
- [ggml/src/ggml-sycl/fattn-sparse.hpp](ggml/src/ggml-sycl/fattn-sparse.hpp)
- [ggml/src/ggml-sycl/fattn.cpp](ggml/src/ggml-sycl/fattn.cpp)
- [ggml/src/ggml-sycl/fattn.hpp](ggml/src/ggml-sycl/fattn.hpp)
- [ggml/src/ggml-sycl/fused-gemm-esimd.cpp](ggml/src/ggml-sycl/fused-gemm-esimd.cpp)
- [ggml/src/ggml-sycl/fused-gemm-esimd.hpp](ggml/src/ggml-sycl/fused-gemm-esimd.hpp)
- [ggml/src/ggml-sycl/fused-gemm.cpp](ggml/src/ggml-sycl/fused-gemm.cpp)
- [ggml/src/ggml-sycl/fused-gemm.hpp](ggml/src/ggml-sycl/fused-gemm.hpp)
- [ggml/src/ggml-sycl/fusion.cpp](ggml/src/ggml-sycl/fusion.cpp)
- [ggml/src/ggml-sycl/getrows.cpp](ggml/src/ggml-sycl/getrows.cpp)
- [ggml/src/ggml-sycl/ggml-sycl.cpp](ggml/src/ggml-sycl/ggml-sycl.cpp)
- [ggml/src/ggml-sycl/im2col.cpp](ggml/src/ggml-sycl/im2col.cpp)
- [ggml/src/ggml-sycl/im2col.hpp](ggml/src/ggml-sycl/im2col.hpp)
- [ggml/src/ggml-sycl/memtrace.cpp](ggml/src/ggml-sycl/memtrace.cpp)
- [ggml/src/ggml-sycl/memtrace.hpp](ggml/src/ggml-sycl/memtrace.hpp)
- [ggml/src/ggml-sycl/mmq.cpp](ggml/src/ggml-sycl/mmq.cpp)
- [ggml/src/ggml-sycl/mmvq.cpp](ggml/src/ggml-sycl/mmvq.cpp)
- [ggml/src/ggml-sycl/mmvq.hpp](ggml/src/ggml-sycl/mmvq.hpp)
- [ggml/src/ggml-sycl/norm.cpp](ggml/src/ggml-sycl/norm.cpp)
- [ggml/src/ggml-sycl/norm.hpp](ggml/src/ggml-sycl/norm.hpp)
- [ggml/src/ggml-sycl/outprod.cpp](ggml/src/ggml-sycl/outprod.cpp)
- [ggml/src/ggml-sycl/pad.hpp](ggml/src/ggml-sycl/pad.hpp)
- [ggml/src/ggml-sycl/quants.hpp](ggml/src/ggml-sycl/quants.hpp)
- [ggml/src/ggml-sycl/roll.cpp](ggml/src/ggml-sycl/roll.cpp)
- [ggml/src/ggml-sycl/roll.hpp](ggml/src/ggml-sycl/roll.hpp)
- [ggml/src/ggml-sycl/rope.cpp](ggml/src/ggml-sycl/rope.cpp)
- [ggml/src/ggml-sycl/rope.hpp](ggml/src/ggml-sycl/rope.hpp)
- [ggml/src/ggml-sycl/set_rows.cpp](ggml/src/ggml-sycl/set_rows.cpp)
- [ggml/src/ggml-sycl/set_rows.hpp](ggml/src/ggml-sycl/set_rows.hpp)
- [ggml/src/ggml-sycl/softmax.cpp](ggml/src/ggml-sycl/softmax.cpp)
- [ggml/src/ggml-sycl/softmax.hpp](ggml/src/ggml-sycl/softmax.hpp)
- [ggml/src/ggml-sycl/upscale.hpp](ggml/src/ggml-sycl/upscale.hpp)
- [ggml/src/ggml-sycl/vecdotq.hpp](ggml/src/ggml-sycl/vecdotq.hpp)
- [ggml/src/ggml-sycl/wkv.cpp](ggml/src/ggml-sycl/wkv.cpp)

</details>



## Purpose and scope

The SYCL backend is GGML’s heterogeneous-computing execution engine designed primarily for Intel GPUs (including Data Center Max, Flex, Arc, and integrated graphics). It leverages SYCL, the oneAPI ecosystem, and optionally oneDNN to accelerate tensor operations. This page covers the backend’s build configuration, kernel organization, hardware acceleration paths (such as XMX, ESIMD, and Flash Attention), and precision controls.

Sources: [docs/backend/SYCL.md:18-30](), [ggml/src/ggml-sycl/CMakeLists.txt:1-33](), [ggml/src/ggml-sycl/ggml-sycl.cpp:50-56]()

## Architecture overview

The SYCL backend is structured as the `ggml-sycl` dynamic backend library. Its CMake configuration validates target constraints, detects the oneAPI compiler environment (`icpx` or `clang++`), and links optional components like Level Zero and oneDNN [ggml/src/ggml-sycl/CMakeLists.txt:3-17](), [ggml/src/ggml-sycl/CMakeLists.txt:108-156]().

Core headers like `ggml/src/ggml-sycl/common.hpp` declare shared types, precision configuration enums, error-checking macros, and runtime control flags [ggml/src/ggml-sycl/common.hpp:16-152](). Kernel definitions are split into specialized modules covering element-wise operations, normalization (`norm.cpp`), dequantization (`dequantize.hpp`), quantized matrix-vector multiplication (`mmvq.cpp`, `dmmv.cpp`), and Flash Attention (`fattn.cpp`, `fattn-onednn.cpp`) [ggml/src/ggml-sycl/common.hpp:47-51](), [ggml/src/ggml-sycl/norm.cpp:1-10](), [ggml/src/ggml-sycl/fattn.cpp:14-24]().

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
    MMVQ["mmvq.cpp"]
    FA["fattn.cpp"]

    Build --> CMake
    CMake --> Entry
    Entry --> Shared
    Entry --> Presets
    Entry --> Norm
    Entry --> MMVQ
    Entry --> FA
```

Sources: [ggml/src/ggml-sycl/CMakeLists.txt:21-33](), [ggml/src/ggml-sycl/ggml-sycl.cpp:64-94](), [ggml/src/ggml-sycl/common.hpp:47-56](), [ggml/src/ggml-sycl/presets.hpp:13-21]()

## Build System and Scripts

CMake options include:
- `GGML_SYCL`: Enables the SYCL backend
- `GGML_SYCL_F16`: Builds with FP16 precision support
- `GGML_SYCL_SUPPORT_LEVEL_ZERO_API`: Links against the Level Zero loader (`ze_loader`) for direct device-memory allocation, bypassing DMA-buf/TTM system RAM staging [ggml/src/ggml-sycl/CMakeLists.txt:109-128]()
- `GGML_SYCL_DNN`: Integrates oneDNN for accelerated SDPA and GEMM primitives [ggml/src/ggml-sycl/CMakeLists.txt:143-155]()

Sources: [ggml/src/ggml-sycl/CMakeLists.txt:3-18](), [ggml/src/ggml-sycl/CMakeLists.txt:108-156]()

### Concept-to-code map: build and initialization

**Diagram: build script and configuration flow**

```mermaid
flowchart TD
    CMake["CMakeLists.txt"]
    Target["GGML_SYCL_TARGET=INTEL"]
    L0["Level Zero ze_loader"]
    DNNL["oneDNN dnnl-config.cmake"]
    Library["ggml-sycl backend library"]

    CMake --> Target
    CMake --> L0
    CMake --> DNNL
    Target --> Library
    L0 --> Library
    DNNL --> Library
```

Sources: [ggml/src/ggml-sycl/CMakeLists.txt:3-18](), [ggml/src/ggml-sycl/CMakeLists.txt:108-156]()

## Kernel and Data-Flow Patterns

### Quantized Matrix-Vector Multiplication (MMVQ) and ESIMD
`mmvq.cpp` and `esimd.hpp` implement high-performance quantized matrix-vector routines. Using Intel Explicit SIMD (ESIMD) extensions, kernels load activation slices and weight blocks, dequantize them into chunks, and execute fused MAC chains [ggml/src/ggml-sycl/mmvq.cpp:64-113](). The multi-column reordered kernels support fused epilogues like `glu(gate, up)` and adaptive row-work partitioning [ggml/src/ggml-sycl/mmvq.cpp:64-122](). Block sizes and warp constants are defined centrally in `presets.hpp` [ggml/src/ggml-sycl/presets.hpp:16-76]().

Sources: [ggml/src/ggml-sycl/mmvq.cpp:64-122](), [ggml/src/ggml-sycl/esimd.hpp:13-147](), [ggml/src/ggml-sycl/presets.hpp:16-76]()

### Element-Wise Operations
Element-wise transformation kernels (such as GELU, Silu, and sigmoid) handle native types as well as `sycl::ext::oneapi::bfloat16` by casting through standard floating-point types or calling experimental math intrinsics [ggml/src/ggml-sycl/common.hpp:37-42](), [ggml/src/ggml-sycl/dmmv.cpp:23-31]().

Sources: [ggml/src/ggml-sycl/common.hpp:37-42](), [ggml/src/ggml-sycl/dmmv.cpp:23-31]()

### Flash Attention and oneDNN SDPA
`fattn.cpp` manages Flash Attention kernel dispatch, selecting between vector, DPAS, oneDNN, and tile paths [ggml/src/ggml-sycl/fattn.cpp:14-24]()

`fattn-onednn.cpp` implements the oneDNN fused graph SDPA path (`ggml_sycl_flash_attn_ext_onednn`). It verifies supported tensor structures (such as F16 or standard quantized K/V caches like Q4_0–Q8_0), binds F16 KV caches in place when memory strides allow, and compiles contiguous-input GQA SDPA graphs (`MatMul->Divide->Add->SoftMax->MatMul`) [ggml/src/ggml-sycl/fattn-onednn.hpp:11-12](), [ggml/src/ggml-sycl/fattn-onednn.cpp:18-120]().

Sources: [ggml/src/ggml-sycl/fattn.cpp:14-24](), [ggml/src/ggml-sycl/fattn-onednn.hpp:11-12](), [ggml/src/ggml-sycl/fattn-onednn.cpp:18-167]()

**Diagram: Flash Attention kernel dispatch pipeline**

```mermaid
flowchart TD
    Invoke["ggml_sycl_flash_attn_ext_onednn_supported"]
    CheckEnabled{"g_ggml_sycl_fa_onednn"}
    CheckGemm{"ggml_sycl_dnnl_has_optimized_gemm"}
    OnednnKernel["oneDNN SDPA Path"]
    FallbackKernel["Native FA Kernel"]

    Invoke --> CheckEnabled
    CheckEnabled -->|"yes"| CheckGemm
    CheckEnabled -->|"no"| FallbackKernel
    CheckGemm -->|"yes"| OnednnKernel
    CheckGemm -->|"no"| FallbackKernel
```

Sources: [ggml/src/ggml-sycl/fattn-onednn.cpp:43-92]()

## Precision and Optimization Controls

Runtime behavior and compilation settings are controlled via global variables declared in `common.hpp` and defined across backend source files:
- `g_ggml_sycl_enable_optimize`, `g_ggml_sycl_enable_fusion`, `g_ggml_sycl_enable_esimd`: Control ESIMD and kernel fusion optimizations [ggml/src/ggml-sycl/common.hpp:72-77]().
- `g_ggml_sycl_xmx_gather_types`: Bitmask representing which quantized weight formats (`IQ4_NL`, `Q4_K`, `Q8_0`, etc.) use XMX dequant-GEMM paths [ggml/src/ggml-sycl/common.hpp:84-102]().
- `g_ggml_sycl_dynamic_precision`: Selects operating precision (`F16`, `BF16`, `TF32`, or `F32`) for matrix multiplication operands [ggml/src/ggml-sycl/common.hpp:116-127]().
- `g_ggml_sycl_fa_onednn`: Enables or disables oneDNN graph SDPA execution [ggml/src/ggml-sycl/common.hpp:146]().

Sources: [ggml/src/ggml-sycl/common.hpp:70-151]()

## Summary: Concept-to-Code Map

This map associates backend tasks with their concrete code implementations.

**Diagram: Natural-language tasks mapped to SYCL code entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        QuantizedMMV["ESIMD Quantized MatVec"]
        FlashAttn["Flash Attention Dispatch"]
        OneDNNFA["oneDNN Graph SDPA"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        MMVQ["ggml-sycl/mmvq.cpp"]
        ESIMD["ggml-sycl/esimd.hpp"]
        Fattn["ggml-sycl/fattn.cpp"]
        Onednn["ggml-sycl/fattn-onednn.cpp"]
    end

    QuantizedMMV --> MMVQ
    QuantizedMMV --> ESIMD
    FlashAttn --> Fattn
    OneDNNFA --> Onednn
```

Sources: [ggml/src/ggml-sycl/mmvq.cpp:64-113](), [ggml/src/ggml-sycl/esimd.hpp:13-33](), [ggml/src/ggml-sycl/fattn.cpp:97-140](), [ggml/src/ggml-sycl/fattn-onednn.cpp:18-120]()

---

# Page: HIP, CANN, and Other Backends

# HIP, CANN, and Other Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devops/llama-cli-cann.Dockerfile](.devops/llama-cli-cann.Dockerfile)
- [.github/workflows/build-and-test-snapdragon.yml](.github/workflows/build-and-test-snapdragon.yml)
- [cmake/arm64-linux-clang.cmake](cmake/arm64-linux-clang.cmake)
- [cmake/arm64-windows-llvm.cmake](cmake/arm64-windows-llvm.cmake)
- [docs/backend/CANN.md](docs/backend/CANN.md)
- [docs/backend/OPENCL.md](docs/backend/OPENCL.md)
- [docs/backend/OPENVINO.md](docs/backend/OPENVINO.md)
- [docs/backend/ZenDNN.md](docs/backend/ZenDNN.md)
- [docs/backend/snapdragon/CMakeUserPresets.json](docs/backend/snapdragon/CMakeUserPresets.json)
- [docs/backend/snapdragon/README.md](docs/backend/snapdragon/README.md)
- [docs/backend/snapdragon/developer.md](docs/backend/snapdragon/developer.md)
- [docs/backend/snapdragon/linux.md](docs/backend/snapdragon/linux.md)
- [docs/backend/snapdragon/windows.md](docs/backend/snapdragon/windows.md)
- [docs/backend/zDNN.md](docs/backend/zDNN.md)
- [docs/ops/WebGPU.csv](docs/ops/WebGPU.csv)
- [docs/ops/ZenDNN.csv](docs/ops/ZenDNN.csv)
- [ggml/include/ggml-rpc.h](ggml/include/ggml-rpc.h)
- [ggml/include/ggml-zendnn.h](ggml/include/ggml-zendnn.h)
- [ggml/src/ggml-cann/CMakeLists.txt](ggml/src/ggml-cann/CMakeLists.txt)
- [ggml/src/ggml-cann/acl_tensor.cpp](ggml/src/ggml-cann/acl_tensor.cpp)
- [ggml/src/ggml-cann/acl_tensor.h](ggml/src/ggml-cann/acl_tensor.h)
- [ggml/src/ggml-cann/aclnn_ops.cpp](ggml/src/ggml-cann/aclnn_ops.cpp)
- [ggml/src/ggml-cann/aclnn_ops.h](ggml/src/ggml-cann/aclnn_ops.h)
- [ggml/src/ggml-cann/common.h](ggml/src/ggml-cann/common.h)
- [ggml/src/ggml-cann/ggml-cann.cpp](ggml/src/ggml-cann/ggml-cann.cpp)
- [ggml/src/ggml-hexagon/CMakeLists.txt](ggml/src/ggml-hexagon/CMakeLists.txt)
- [ggml/src/ggml-hexagon/ggml-hexagon.cpp](ggml/src/ggml-hexagon/ggml-hexagon.cpp)
- [ggml/src/ggml-hexagon/htp-common.h](ggml/src/ggml-hexagon/htp-common.h)
- [ggml/src/ggml-hexagon/htp-fusion.cpp](ggml/src/ggml-hexagon/htp-fusion.cpp)
- [ggml/src/ggml-hexagon/htp-fusion.h](ggml/src/ggml-hexagon/htp-fusion.h)
- [ggml/src/ggml-hexagon/htp-kparams.cpp](ggml/src/ggml-hexagon/htp-kparams.cpp)
- [ggml/src/ggml-hexagon/htp-kparams.h](ggml/src/ggml-hexagon/htp-kparams.h)
- [ggml/src/ggml-hexagon/htp-opnode.cpp](ggml/src/ggml-hexagon/htp-opnode.cpp)
- [ggml/src/ggml-hexagon/htp-opnode.h](ggml/src/ggml-hexagon/htp-opnode.h)
- [ggml/src/ggml-hexagon/htp-repack.cpp](ggml/src/ggml-hexagon/htp-repack.cpp)
- [ggml/src/ggml-hexagon/htp-repack.h](ggml/src/ggml-hexagon/htp-repack.h)
- [ggml/src/ggml-hexagon/htp/CMakeLists.txt](ggml/src/ggml-hexagon/htp/CMakeLists.txt)
- [ggml/src/ggml-hexagon/htp/concat-ops.c](ggml/src/ggml-hexagon/htp/concat-ops.c)
- [ggml/src/ggml-hexagon/htp/concat-ops.h](ggml/src/ggml-hexagon/htp/concat-ops.h)
- [ggml/src/ggml-hexagon/htp/cpy-ops.c](ggml/src/ggml-hexagon/htp/cpy-ops.c)
- [ggml/src/ggml-hexagon/htp/cpy-ops.h](ggml/src/ggml-hexagon/htp/cpy-ops.h)
- [ggml/src/ggml-hexagon/htp/flash-attn-ops.c](ggml/src/ggml-hexagon/htp/flash-attn-ops.c)
- [ggml/src/ggml-hexagon/htp/flash-attn-ops.h](ggml/src/ggml-hexagon/htp/flash-attn-ops.h)
- [ggml/src/ggml-hexagon/htp/gated-delta-net-ops.c](ggml/src/ggml-hexagon/htp/gated-delta-net-ops.c)
- [ggml/src/ggml-hexagon/htp/gated-delta-net-ops.h](ggml/src/ggml-hexagon/htp/gated-delta-net-ops.h)
- [ggml/src/ggml-hexagon/htp/gather-rows.c](ggml/src/ggml-hexagon/htp/gather-rows.c)
- [ggml/src/ggml-hexagon/htp/gather-rows.h](ggml/src/ggml-hexagon/htp/gather-rows.h)
- [ggml/src/ggml-hexagon/htp/get-rows-ops.c](ggml/src/ggml-hexagon/htp/get-rows-ops.c)
- [ggml/src/ggml-hexagon/htp/get-rows-ops.h](ggml/src/ggml-hexagon/htp/get-rows-ops.h)
- [ggml/src/ggml-hexagon/htp/hex-utils.h](ggml/src/ggml-hexagon/htp/hex-utils.h)
- [ggml/src/ggml-hexagon/htp/hmx-mm-kernels-tiled.h](ggml/src/ggml-hexagon/htp/hmx-mm-kernels-tiled.h)
- [ggml/src/ggml-hexagon/htp/hmx-utils.h](ggml/src/ggml-hexagon/htp/hmx-utils.h)
- [ggml/src/ggml-hexagon/htp/htp-ctx.h](ggml/src/ggml-hexagon/htp/htp-ctx.h)
- [ggml/src/ggml-hexagon/htp/htp-ops.h](ggml/src/ggml-hexagon/htp/htp-ops.h)
- [ggml/src/ggml-hexagon/htp/htp-swiv.py](ggml/src/ggml-hexagon/htp/htp-swiv.py)
- [ggml/src/ggml-hexagon/htp/htp-tensor.h](ggml/src/ggml-hexagon/htp/htp-tensor.h)
- [ggml/src/ggml-hexagon/htp/htp_iface.idl](ggml/src/ggml-hexagon/htp/htp_iface.idl)
- [ggml/src/ggml-hexagon/htp/hvx-arith.h](ggml/src/ggml-hexagon/htp/hvx-arith.h)
- [ggml/src/ggml-hexagon/htp/hvx-base.h](ggml/src/ggml-hexagon/htp/hvx-base.h)
- [ggml/src/ggml-hexagon/htp/hvx-mm-kernels-tiled.h](ggml/src/ggml-hexagon/htp/hvx-mm-kernels-tiled.h)
- [ggml/src/ggml-hexagon/htp/hvx-norm.h](ggml/src/ggml-hexagon/htp/hvx-norm.h)
- [ggml/src/ggml-hexagon/htp/hvx-quant.h](ggml/src/ggml-hexagon/htp/hvx-quant.h)
- [ggml/src/ggml-hexagon/htp/hvx-sigmoid.h](ggml/src/ggml-hexagon/htp/hvx-sigmoid.h)
- [ggml/src/ggml-hexagon/htp/main.c](ggml/src/ggml-hexagon/htp/main.c)
- [ggml/src/ggml-hexagon/htp/matmul-ops.c](ggml/src/ggml-hexagon/htp/matmul-ops.c)
- [ggml/src/ggml-hexagon/htp/matmul-ops.h](ggml/src/ggml-hexagon/htp/matmul-ops.h)
- [ggml/src/ggml-hexagon/htp/rope-ops.c](ggml/src/ggml-hexagon/htp/rope-ops.c)
- [ggml/src/ggml-hexagon/htp/set-rows-ops.c](ggml/src/ggml-hexagon/htp/set-rows-ops.c)
- [ggml/src/ggml-hexagon/htp/softmax-ops.c](ggml/src/ggml-hexagon/htp/softmax-ops.c)
- [ggml/src/ggml-hexagon/htp/ssm-conv.c](ggml/src/ggml-hexagon/htp/ssm-conv.c)
- [ggml/src/ggml-hexagon/htp/ssm-conv.h](ggml/src/ggml-hexagon/htp/ssm-conv.h)
- [ggml/src/ggml-hexagon/htp/unary-ops.c](ggml/src/ggml-hexagon/htp/unary-ops.c)
- [ggml/src/ggml-hexagon/htp/unary-ops.h](ggml/src/ggml-hexagon/htp/unary-ops.h)
- [ggml/src/ggml-hexagon/libggml-htp.inf](ggml/src/ggml-hexagon/libggml-htp.inf)
- [ggml/src/ggml-opencl/CMakeLists.txt](ggml/src/ggml-opencl/CMakeLists.txt)
- [ggml/src/ggml-opencl/cl-program-cache.cpp](ggml/src/ggml-opencl/cl-program-cache.cpp)
- [ggml/src/ggml-opencl/cl-program-cache.h](ggml/src/ggml-opencl/cl-program-cache.h)
- [ggml/src/ggml-opencl/fa_tune.h](ggml/src/ggml-opencl/fa_tune.h)
- [ggml/src/ggml-opencl/ggml-opencl.cpp](ggml/src/ggml-opencl/ggml-opencl.cpp)
- [ggml/src/ggml-opencl/kernels/cvt.cl](ggml/src/ggml-opencl/kernels/cvt.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_f16.cl](ggml/src/ggml-opencl/kernels/flash_attn_f16.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_f32.cl](ggml/src/ggml-opencl/kernels/flash_attn_f32.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_f32_f16.cl](ggml/src/ggml-opencl/kernels/flash_attn_f32_f16.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_f32_q4_0.cl](ggml/src/ggml-opencl/kernels/flash_attn_f32_q4_0.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_f32_q8_0.cl](ggml/src/ggml-opencl/kernels/flash_attn_f32_q8_0.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_q8_rows.cl](ggml/src/ggml-opencl/kernels/flash_attn_q8_rows.cl)
- [ggml/src/ggml-opencl/kernels/gemm_noshuffle_q4_1_f32.cl](ggml/src/ggml-opencl/kernels/gemm_noshuffle_q4_1_f32.cl)
- [ggml/src/ggml-opencl/kernels/gemv_moe_mxfp4_f32_ns.cl](ggml/src/ggml-opencl/kernels/gemv_moe_mxfp4_f32_ns.cl)
- [ggml/src/ggml-opencl/kernels/moe_add_id_glu.cl](ggml/src/ggml-opencl/kernels/moe_add_id_glu.cl)
- [ggml/src/ggml-opencl/kernels/moe_combine.cl](ggml/src/ggml-opencl/kernels/moe_combine.cl)
- [ggml/src/ggml-opencl/kernels/moe_reorder_b.cl](ggml/src/ggml-opencl/kernels/moe_reorder_b.cl)
- [ggml/src/ggml-opencl/kernels/moe_sort_by_expert.cl](ggml/src/ggml-opencl/kernels/moe_sort_by_expert.cl)
- [ggml/src/ggml-opencl/kernels/mul_mat_id_utils.cl](ggml/src/ggml-opencl/kernels/mul_mat_id_utils.cl)
- [ggml/src/ggml-opencl/kernels/mul_mm_q8_kq_p8.cl](ggml/src/ggml-opencl/kernels/mul_mm_q8_kq_p8.cl)
- [ggml/src/ggml-opencl/kernels/mul_mm_q8_kq_p8_dk512.cl](ggml/src/ggml-opencl/kernels/mul_mm_q8_kq_p8_dk512.cl)
- [ggml/src/ggml-opencl/kernels/mul_mv_f16_f32_l4.cl](ggml/src/ggml-opencl/kernels/mul_mv_f16_f32_l4.cl)
- [ggml/src/ggml-opencl/kernels/mul_mv_id_mxfp4_f32.cl](ggml/src/ggml-opencl/kernels/mul_mv_id_mxfp4_f32.cl)
- [ggml/src/ggml-opencl/kernels/mul_mv_mxfp4_f32.cl](ggml/src/ggml-opencl/kernels/mul_mv_mxfp4_f32.cl)
- [ggml/src/ggml-opencl/kernels/transpose.cl](ggml/src/ggml-opencl/kernels/transpose.cl)
- [ggml/src/ggml-opencl/libdl.h](ggml/src/ggml-opencl/libdl.h)
- [ggml/src/ggml-openvino/ggml-decoder.cpp](ggml/src/ggml-openvino/ggml-decoder.cpp)
- [ggml/src/ggml-openvino/ggml-decoder.h](ggml/src/ggml-openvino/ggml-decoder.h)
- [ggml/src/ggml-openvino/ggml-openvino-extra.cpp](ggml/src/ggml-openvino/ggml-openvino-extra.cpp)
- [ggml/src/ggml-openvino/ggml-openvino-extra.h](ggml/src/ggml-openvino/ggml-openvino-extra.h)
- [ggml/src/ggml-openvino/ggml-openvino.cpp](ggml/src/ggml-openvino/ggml-openvino.cpp)
- [ggml/src/ggml-openvino/openvino/op_table.cpp](ggml/src/ggml-openvino/openvino/op_table.cpp)
- [ggml/src/ggml-openvino/openvino/op_table.h](ggml/src/ggml-openvino/openvino/op_table.h)
- [ggml/src/ggml-openvino/openvino/utils.cpp](ggml/src/ggml-openvino/openvino/utils.cpp)
- [ggml/src/ggml-openvino/openvino/utils.h](ggml/src/ggml-openvino/openvino/utils.h)
- [ggml/src/ggml-openvino/utils.cpp](ggml/src/ggml-openvino/utils.cpp)
- [ggml/src/ggml-openvino/utils.h](ggml/src/ggml-openvino/utils.h)
- [ggml/src/ggml-rpc/CMakeLists.txt](ggml/src/ggml-rpc/CMakeLists.txt)
- [ggml/src/ggml-rpc/ggml-rpc.cpp](ggml/src/ggml-rpc/ggml-rpc.cpp)
- [ggml/src/ggml-rpc/log.cpp](ggml/src/ggml-rpc/log.cpp)
- [ggml/src/ggml-rpc/log.h](ggml/src/ggml-rpc/log.h)
- [ggml/src/ggml-rpc/transport-apple.cpp](ggml/src/ggml-rpc/transport-apple.cpp)
- [ggml/src/ggml-rpc/transport-apple.h](ggml/src/ggml-rpc/transport-apple.h)
- [ggml/src/ggml-rpc/transport.cpp](ggml/src/ggml-rpc/transport.cpp)
- [ggml/src/ggml-rpc/transport.h](ggml/src/ggml-rpc/transport.h)
- [ggml/src/ggml-webgpu/ggml-webgpu-shader-lib.hpp](ggml/src/ggml-webgpu/ggml-webgpu-shader-lib.hpp)
- [ggml/src/ggml-webgpu/ggml-webgpu.cpp](ggml/src/ggml-webgpu/ggml-webgpu.cpp)
- [ggml/src/ggml-webgpu/pre_wgsl.hpp](ggml/src/ggml-webgpu/pre_wgsl.hpp)
- [ggml/src/ggml-webgpu/wgsl-shaders/binary.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/binary.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/col2im_1d.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/col2im_1d.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/common_decls.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/common_decls.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/conv2d.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/conv2d.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/conv2d_dw.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/conv2d_dw.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_decls.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_decls.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_staging.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_staging.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_tile.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_tile.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_blk.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_blk.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_reduce.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_reduce.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_split.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_split.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/get_rows.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/get_rows.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_decls.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_decls.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_reg_tile.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_reg_tile.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_subgroup_matrix.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_subgroup_matrix.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec_acc.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec_acc.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/pool2d.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/pool2d.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/quant_inner_loops.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/quant_inner_loops.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/scale.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/scale.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/timestep_embedding.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/timestep_embedding.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/unary.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/unary.wgsl)
- [ggml/src/ggml-zdnn/common.hpp](ggml/src/ggml-zdnn/common.hpp)
- [ggml/src/ggml-zdnn/fattn.cpp](ggml/src/ggml-zdnn/fattn.cpp)
- [ggml/src/ggml-zdnn/fattn.hpp](ggml/src/ggml-zdnn/fattn.hpp)
- [ggml/src/ggml-zdnn/ggml-zdnn.cpp](ggml/src/ggml-zdnn/ggml-zdnn.cpp)
- [ggml/src/ggml-zdnn/mmf.cpp](ggml/src/ggml-zdnn/mmf.cpp)
- [ggml/src/ggml-zdnn/mmf.hpp](ggml/src/ggml-zdnn/mmf.hpp)
- [ggml/src/ggml-zdnn/mmq.cpp](ggml/src/ggml-zdnn/mmq.cpp)
- [ggml/src/ggml-zdnn/mmq.hpp](ggml/src/ggml-zdnn/mmq.hpp)
- [ggml/src/ggml-zdnn/quantize.cpp](ggml/src/ggml-zdnn/quantize.cpp)
- [ggml/src/ggml-zdnn/quantize.hpp](ggml/src/ggml-zdnn/quantize.hpp)
- [ggml/src/ggml-zdnn/scratch.cpp](ggml/src/ggml-zdnn/scratch.cpp)
- [ggml/src/ggml-zdnn/scratch.hpp](ggml/src/ggml-zdnn/scratch.hpp)
- [ggml/src/ggml-zdnn/utils.cpp](ggml/src/ggml-zdnn/utils.cpp)
- [ggml/src/ggml-zdnn/utils.hpp](ggml/src/ggml-zdnn/utils.hpp)
- [ggml/src/ggml-zendnn/CMakeLists.txt](ggml/src/ggml-zendnn/CMakeLists.txt)
- [ggml/src/ggml-zendnn/ggml-zendnn.cpp](ggml/src/ggml-zendnn/ggml-zendnn.cpp)
- [scripts/snapdragon/build.py](scripts/snapdragon/build.py)
- [scripts/snapdragon/ggml-hexagon-inspect.py](scripts/snapdragon/ggml-hexagon-inspect.py)
- [scripts/snapdragon/ggml-hexagon-profile.py](scripts/snapdragon/ggml-hexagon-profile.py)
- [scripts/snapdragon/ggml-hexagon-trace.py](scripts/snapdragon/ggml-hexagon-trace.py)
- [scripts/snapdragon/qdc/run_qdc_jobs.py](scripts/snapdragon/qdc/run_qdc_jobs.py)
- [scripts/snapdragon/qdc/tests/linux/run_linux.sh](scripts/snapdragon/qdc/tests/linux/run_linux.sh)
- [scripts/snapdragon/qdc/tests/run_backend_ops_posix.py](scripts/snapdragon/qdc/tests/run_backend_ops_posix.py)
- [scripts/snapdragon/qdc/tests/run_bench_tests_posix.py](scripts/snapdragon/qdc/tests/run_bench_tests_posix.py)
- [scripts/snapdragon/qdc/tests/utils.py](scripts/snapdragon/qdc/tests/utils.py)
- [scripts/snapdragon/run.py](scripts/snapdragon/run.py)
- [scripts/snapdragon/sdk.py](scripts/snapdragon/sdk.py)
- [scripts/snapdragon/setup-sdk.py](scripts/snapdragon/setup-sdk.py)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/rpc/README.md](tools/rpc/README.md)
- [tools/rpc/rpc-server.cpp](tools/rpc/rpc-server.cpp)

</details>



## Purpose and Scope

This page covers GGML backends beyond the primary CUDA, Metal, Vulkan, and SYCL backends. The supplied source excerpts provide detailed implementation for CANN (Huawei Ascend), Hexagon (Qualcomm Snapdragon), WebGPU, OpenCL, and RPC, while also identifying headers and build setups for HIP, MUSA, zDNN, ZenDNN, OpenVINO, VirtGPU, BLAS, and ExecuTorch. Each section details architecture, memory management, operation routing, and code patterns.

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:1-199](), [ggml/src/ggml-hexagon/ggml-hexagon.cpp:46-95](), [ggml/src/ggml-webgpu/ggml-webgpu.cpp:17-182](), [ggml/src/ggml-opencl/ggml-opencl.cpp:1-123](), [ggml/src/ggml-rpc/ggml-rpc.cpp:1-115]()

---

## Backend Architecture and Registration

GGML backends implement a unified plugin interface where each hardware accelerator registers its device enumeration, buffer allocation, tensor operations, and graph scheduler via `ggml_backend_reg_t` structures. Accelerators such as CANN, Hexagon, WebGPU, and OpenCL translate GGML execution graphs into device-specific command buffers, API calls, or compiled shader kernels.

### Backend Topology

```mermaid
graph LR
    GGML["GGML Tensor Graph"]
    SCHED["ggml-backend Scheduler"]
    CANN["ggml-cann (Ascend ACL)"]
    HEX["ggml-hexagon (HTP/DSP)"]
    WGPU["ggml-webgpu (WGSL)"]
    CL["ggml-opencl (OpenCL C)"]
    RPC["ggml-rpc (Network Transport)"]
    
    GGML --> SCHED
    SCHED --> CANN
    SCHED --> HEX
    SCHED --> WGPU
    SCHED --> CL
    SCHED --> RPC
```

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:147-192](), [ggml/src/ggml-hexagon/ggml-hexagon.cpp:46-64](), [ggml/src/ggml-webgpu/ggml-webgpu.cpp:117-170](), [ggml/src/ggml-opencl/ggml-opencl.cpp:77-87](), [ggml/src/ggml-rpc/ggml-rpc.cpp:57-83]()

---

## CANN Backend (Huawei Ascend)

The CANN (Compute Architecture for Neural Networks) backend integrates Huawei Ascend NPUs into GGML using the Ascend Computing Language (ACL) and `aclnn` operator library [ggml/src/ggml-cann/ggml-cann.cpp:31-97](), [ggml/src/ggml-cann/aclnn_ops.cpp:23-88]().

### Initialization and Device Management

Device initialization is handled by `ggml_cann_init()`, which queries device counts via `aclrtGetDeviceCount()`, evaluates Virtual Memory Management (VMM) granularity via `aclrtMemGetAllocationGranularity()`, and checks available VRAM [ggml/src/ggml-cann/ggml-cann.cpp:147-178](). Thread-local state tracks active devices using `g_current_cann_device` and `ggml_cann_set_device()` [ggml/src/ggml-cann/ggml-cann.cpp:73-97]().

### Operator Dispatch

Operations are dispatched via ACLNN wrappers (`aclnn_ops.cpp`) that map GGML tensors to `aclTensor` descriptors. Helper functions like `bcast_shape()` and `ggml_cann_op_unary_gated()` handle broadcasting rules and specialized gated activations (such as fused SwiGLU) by splitting tensors and invoking `InplaceMul` [ggml/src/ggml-cann/aclnn_ops.cpp:99-160]().

**Diagram: CANN Device Initialization & Op Flow**

```mermaid
graph LR
    INIT["ggml_cann_init"] --> COUNT["aclrtGetDeviceCount"]
    COUNT --> VMM["aclrtMemGetAllocationGranularity"]
    VMM --> DEV["ggml_cann_device_info"]
    OP["GGML Graph Op"] --> WRAP["ggml_cann_op_unary"]
    WRAP --> ACL["aclnn Operator API"]
    ACL --> NPU["Ascend Device Execution"]
```

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:73-192](), [ggml/src/ggml-cann/aclnn_ops.cpp:99-160]()

### Natural-Language Concepts Mapped to CANN Code Entities

```mermaid
graph LR
    subgraph "Natural language"
        SETDEV["Set active CANN device"]
        INITDEV["Initialize CANN device info & VMM"]
        HANDLEERR["Handle CANN/ACL error"]
        UNARY["Execute unary operation"]
    end
    subgraph "Code entities"
        SDEV["ggml_cann_set_device"]
        IINF["ggml_cann_init"]
        ERR["ggml_cann_error"]
        UOP["ggml_cann_op_unary"]
    end
    SETDEV --> SDEV
    INITDEV --> IINF
    HANDLEERR --> ERR
    UNARY --> UOP
```

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:62-97](), [ggml/src/ggml-cann/ggml-cann.cpp:147-178](), [ggml/src/ggml-cann/aclnn_ops.cpp:119-128]()

---

## Hexagon Backend (Qualcomm DSP)

The Hexagon backend bridges the host CPU with Qualcomm's Hexagon Tensor Processor (HTP) via `libggml-hexagon` and remote DSP RPC calls [ggml/src/ggml-hexagon/ggml-hexagon.cpp:46-64](), [ggml/src/ggml-hexagon/htp/main.c:124-150]().

### Runtime Configuration and Opcodes

The backend accepts configuration parameters including Arch version, core counts (`opt_nhvx`, `opt_nhmx`), VTCM size overrides (`opt_vtcm_size`), power modes (`htp_power_mode_from_str`), and buffer size limits [ggml/src/ggml-hexagon/ggml-hexagon.cpp:84-154](). `htp_op_code` enumerates supported operations ranging from basic arithmetic (`HTP_OP_ADD`) to matrix multiplication (`HTP_OP_MUL_MAT`), Flash Attention (`HTP_OP_FLASH_ATTN_EXT`), and state-space models (`HTP_OP_SSM_SCAN`) [ggml/src/ggml-hexagon/htp/htp-ops.h:46-133]().

### Memory Mapping and Transport

On the DSP side (`main.c`), `htp_mmap` handles standard and extended HAP memory mapping (`HAP_mmap2`, `HAP_mem_request`) for zero-copy buffer sharing between application space and DSP vector memory [ggml/src/ggml-hexagon/htp/main.c:53-102]().

Sources: [ggml/src/ggml-hexagon/ggml-hexagon.cpp:84-154](), [ggml/src/ggml-hexagon/htp/htp-ops.h:46-133](), [ggml/src/ggml-hexagon/htp/main.c:53-102]()

---

## WebGPU Backend (Browser and Native WebGPU Platforms)

The WebGPU backend provides cross-platform GPU execution via Sg/WGSL shaders, supporting Vulkan, Metal, and D3D12 backends via Dawn/wgpu-native or browser runtimes [ggml/src/ggml-webgpu/ggml-webgpu.cpp:6-33]().

### Parameter Arena and Dispatch

Uniform parameters are managed through `webgpu_param_arena`, allocating aligned uniform slices per batch and resetting the slot cursor upon submission [ggml/src/ggml-webgpu/ggml-webgpu.cpp:117-155](). `webgpu_dispatch_desc` bundles a `webgpu_pipeline`, shader parameters, bind group entries, and a 2D workgroup grid computed by `compute_2d_workgroups()` [ggml/src/ggml-webgpu/ggml-webgpu.cpp:35-43](), [ggml/src/ggml-webgpu/ggml-webgpu.cpp:158-170](). Tensor offsets are calculated relative to a mock base pointer `webgpu_ptr_base` [ggml/src/ggml-webgpu/ggml-webgpu.cpp:99-106]().

Sources: [ggml/src/ggml-webgpu/ggml-webgpu.cpp:35-43](), [ggml/src/ggml-webgpu/ggml-webgpu.cpp:99-106](), [ggml/src/ggml-webgpu/ggml-webgpu.cpp:117-170]()

---

## OpenCL Backend (Adreno and Cross-Platform)

The OpenCL backend (`ggml-opencl`) compiles and executes OpenCL C kernels for mobile and desktop GPUs, with specific optimizations for Qualcomm Adreno architectures [ggml/src/ggml-opencl/ggml-opencl.cpp:1-123](), [ggml/src/ggml-opencl/CMakeLists.txt:1-61]().

### Kernels and Program Caching

The build system compiles a comprehensive suite of compute kernels (`mul_mv_f32_f32`, `gemm_moe_q4_0_f32_ns`, Flash Attention decompositions, quantizations) with support for kernel embedding via Python scripts and binary caching (`cl-program-cache.cpp`) [ggml/src/ggml-opencl/CMakeLists.txt:27-231](). Fast-division parameters (`fastdiv_vals`) are precomputed to optimize index arithmetic inside compute kernels [ggml/src/ggml-opencl/ggml-opencl.cpp:94-117]().

Sources: [ggml/src/ggml-opencl/ggml-opencl.cpp:88-117](), [ggml/src/ggml-opencl/CMakeLists.txt:1-231]()

---

## RPC Backend (Distributed Inference)

The RPC backend (`ggml-rpc`) enables distributed model execution across multiple nodes or devices by serializing tensors, buffers, and compute graphs over network transports [ggml/src/ggml-rpc/ggml-rpc.cpp:1-123]().

### Protocol and Commands

Commands are enumerated in `rpc_cmd`, covering buffer lifecycle management (`RPC_CMD_ALLOC_BUFFER`, `RPC_CMD_FREE_BUFFER`), tensor transfer (`RPC_CMD_SET_TENSOR`, `RPC_CMD_GET_TENSOR`, `RPC_CMD_SET_TENSOR_HASH`), graph compute (`RPC_CMD_GRAPH_COMPUTE`), and collective communications (`RPC_CMD_COMM_ALLREDUCE`) [ggml/src/ggml-rpc/ggml-rpc.cpp:57-83](). Large tensors (>10MB) utilize hash-based validation (`RPC_CMD_SET_TENSOR_HASH`) to avoid redundant network transfers [ggml/src/ggml-rpc/ggml-rpc.cpp:117-118]().

Sources: [ggml/src/ggml-rpc/ggml-rpc.cpp:1-123]()

---

## Other Backends Overview

| Backend | Code Path / Module | Role and Implementation Summary |
|---|---|---|
| HIP / ROCm | `ggml/src/ggml-cuda/vendors/hip.h` | Provides HIP compatibility headers for compiling CUDA kernels on AMD ROCm hardware. |
| MUSA | Inventory reference | Multi-destination architecture acceleration backend for Moore Threads GPUs. |
| zDNN | `ggml/src/ggml-zdnn/ggml-zdnn.cpp` | IBM zSystems Deep Neural Network accelerator backend. |
| ZenDNN | `ggml/src/ggml-zendnn/ggml-zendnn.cpp` | AMD ZenDNN library integration for CPU acceleration on AMD EPYC processors. |
| OpenVINO | `ggml/src/ggml-openvino/ggml-openvino.cpp` | Intel OpenVINO runtime backend for inference on Intel CPUs, GPUs, and NPUs. |
| ExecuTorch | `ggml/src/ggml-et/ggml-et.cpp` | PyTorch ExecuTorch backend integration. |
| VirtGPU | Virtualization layer | GPU virtualization backend for virtual machine guest rendering. |
| BLAS | System BLAS integration | OpenBLAS / Apple Accelerate BLAS backend for general matrix-matrix multiplication fallback. |

Sources: [ggml/src/ggml-cuda/vendors/hip.h:1-1](), [ggml/src/ggml-zdnn/ggml-zdnn.cpp:1-1](), [ggml/src/ggml-zendnn/ggml-zendnn.cpp:1-1](), [ggml/src/ggml-openvino/ggml-openvino.cpp:1-1]()

---

# Page: Backend Testing and Validation

# Backend Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/backend/BLIS.md](docs/backend/BLIS.md)
- [docs/ops.md](docs/ops.md)
- [docs/ops/BLAS.csv](docs/ops/BLAS.csv)
- [docs/ops/CANN.csv](docs/ops/CANN.csv)
- [docs/ops/CPU.csv](docs/ops/CPU.csv)
- [docs/ops/CUDA.csv](docs/ops/CUDA.csv)
- [docs/ops/ET.csv](docs/ops/ET.csv)
- [docs/ops/Metal.csv](docs/ops/Metal.csv)
- [docs/ops/SYCL.csv](docs/ops/SYCL.csv)
- [docs/ops/Vulkan.csv](docs/ops/Vulkan.csv)
- [docs/ops/zDNN.csv](docs/ops/zDNN.csv)
- [examples/convert-llama2c-to-ggml/README.md](examples/convert-llama2c-to-ggml/README.md)
- [ggml/src/ggml-cpu/unary-ops.cpp](ggml/src/ggml-cpu/unary-ops.cpp)
- [ggml/src/ggml-cpu/unary-ops.h](ggml/src/ggml-cpu/unary-ops.h)
- [ggml/src/ggml-cuda/mean.cu](ggml/src/ggml-cuda/mean.cu)
- [ggml/src/ggml-cuda/mean.cuh](ggml/src/ggml-cuda/mean.cuh)
- [ggml/src/ggml-cuda/reduce_rows.cuh](ggml/src/ggml-cuda/reduce_rows.cuh)
- [ggml/src/ggml-cuda/sum.cu](ggml/src/ggml-cuda/sum.cu)
- [ggml/src/ggml-cuda/sumrows.cu](ggml/src/ggml-cuda/sumrows.cu)
- [ggml/src/ggml-cuda/sumrows.cuh](ggml/src/ggml-cuda/sumrows.cuh)
- [ggml/src/ggml-sycl/backend.hpp](ggml/src/ggml-sycl/backend.hpp)
- [ggml/src/ggml-sycl/binbcast.cpp](ggml/src/ggml-sycl/binbcast.cpp)
- [ggml/src/ggml-sycl/binbcast.hpp](ggml/src/ggml-sycl/binbcast.hpp)
- [ggml/src/ggml-sycl/concat.cpp](ggml/src/ggml-sycl/concat.cpp)
- [ggml/src/ggml-sycl/conv.cpp](ggml/src/ggml-sycl/conv.cpp)
- [ggml/src/ggml-sycl/element_wise.cpp](ggml/src/ggml-sycl/element_wise.cpp)
- [ggml/src/ggml-sycl/element_wise.hpp](ggml/src/ggml-sycl/element_wise.hpp)
- [ggml/src/ggml-sycl/gla.cpp](ggml/src/ggml-sycl/gla.cpp)
- [ggml/src/ggml-sycl/presets.hpp](ggml/src/ggml-sycl/presets.hpp)
- [ggml/src/ggml-sycl/set.cpp](ggml/src/ggml-sycl/set.cpp)
- [ggml/src/ggml-sycl/set.hpp](ggml/src/ggml-sycl/set.hpp)
- [ggml/src/ggml-sycl/tsembd.cpp](ggml/src/ggml-sycl/tsembd.cpp)
- [ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp](ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp)
- [scripts/compare-commits.sh](scripts/compare-commits.sh)
- [scripts/compare-llama-bench.py](scripts/compare-llama-bench.py)
- [scripts/create_ops_docs.py](scripts/create_ops_docs.py)
- [tools/llama-bench/README.md](tools/llama-bench/README.md)
- [tools/llama-bench/llama-bench.cpp](tools/llama-bench/llama-bench.cpp)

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

Diagram: TestFrameworkResponsibilities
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

Diagram: SupportTestingPipeline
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

Diagram: VulkanShaderCompilationFlow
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

Diagram: BenchmarkingDataFlow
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

Diagram: ValidationEntitiesMapping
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
- [common/common.cpp](common/common.cpp)
- [common/common.h](common/common.h)
- [common/http.h](common/http.h)
- [include/llama.h](include/llama.h)
- [src/llama.cpp](src/llama.cpp)
- [tools/cli/README.md](tools/cli/README.md)
- [tools/cli/cli.cpp](tools/cli/cli.cpp)
- [tools/completion/README.md](tools/completion/README.md)
- [tools/server/README.md](tools/server/README.md)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-context.h](tools/server/server-context.h)
- [tools/server/server-cors-proxy.h](tools/server/server-cors-proxy.h)
- [tools/server/server-http.cpp](tools/server/server-http.cpp)
- [tools/server/server-http.h](tools/server/server-http.h)
- [tools/server/server-models.cpp](tools/server/server-models.cpp)
- [tools/server/server-models.h](tools/server/server-models.h)
- [tools/server/server-task.cpp](tools/server/server-task.cpp)
- [tools/server/server-task.h](tools/server/server-task.h)
- [tools/server/server.cpp](tools/server/server.cpp)
- [tools/server/tests/unit/test_proxy.py](tools/server/tests/unit/test_proxy.py)
- [tools/server/tests/unit/test_router.py](tools/server/tests/unit/test_router.py)
- [tools/server/tests/unit/test_security.py](tools/server/tests/unit/test_security.py)
- [tools/server/tests/utils.py](tools/server/tests/utils.py)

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
    CLI["Localcommand-linetools"]
    EX["LLAMA_EXAMPLE_CLI"]
    ARGS["common_arg_defs"]
    CLI --> EX
    CLI --> ARGS

    HTTP["HTTPinferenceservice"]
    SERVER["llama_server"]
    ROUTES["server_register_routes"]
    HTTP --> SERVER
    SERVER --> ROUTES

    ROUTER["Multi-modelrouter"]
    ROLE["SERVER_ROLE_ROUTER"]
    MODELS["server_models"]
    ROUTER --> ROLE
    ROUTER --> MODELS

    MEDIA["Multimodalandspeechtools"]
    MTMD["LLAMA_EXAMPLE_MTMD"]
    TTS["LLAMA_EXAMPLE_TTS"]
    MEDIA --> MTMD
    MEDIA --> TTS

    TOOLS["Built-intoolsandMCP"]
    STOOLS["server_tools"]
    TOOLS --> STOOLS
```
Sources: [common/common.h:89-118](), [common/arg.cpp:54-61](), [tools/server/server.cpp:1-8](), [tools/server/server.cpp:49-53,106-115,172-175](), [tools/server/server-models.cpp:1-13]()

## 6.1. Command-Line Tools

The command-line tool family includes interactive inference and utility tasks such as benchmarking, perplexity evaluation, completion, tokenization, results handling, parameter fitting, and diffusion. The common example categories include CLI, benchmark, perplexity, tokenization, results, fit-params, and diffusion [common/common.h:89-118]().

For details, see [Command-Line Tools](#6.1).

Sources: [common/common.h:89-118]()

## 6.2. llama-server HTTP API

`llama-server` provides an HTTP interface to inference. Its README describes OpenAI-compatible chat, responses, and embeddings routes, Anthropic Messages compatibility, reranking, multimodal API support, monitoring, function calling, and a Web UI. The server source registers routes through `server_register_routes`; request exceptions are wrapped into HTTP error responses [tools/server/README.md:1-20]() [tools/server/server.cpp:62-100,172-175]().

For details, see [llama-server HTTP API](#6.2).

Sources: [tools/server/README.md:1-20](), [tools/server/server.cpp:62-100,172-175]()

## 6.3. Router Mode and Model Management

The server identifies its role from whether a model is configured: a server without a model is treated as a router, while a configured model yields an instance role. Model-management code includes a `server_monitor` that watches child processes and processes watch, stop, and quit commands [tools/server/server.cpp:106-115]() [tools/server/server-models.cpp:52-84,112-143]().

For details, see [Router Mode and Model Management](#6.3).

Sources: [tools/server/server.cpp:106-115](), [tools/server/server-models.cpp:52-84,112-143]()

## 6.4. Web UI

The server README identifies an easy-to-use Web UI as part of the server offering. This page treats the browser interface as a user-facing layer alongside the HTTP API; implementation and build details belong in the child page [tools/server/README.md:3-5,7-20]().

For details, see [Web UI](#6.4).

Sources: [tools/server/README.md:3-5,7-20]()

## 6.5. Multimodal Support (libmtmd)

Multimodal inference is represented in the shared tool categories by `LLAMA_EXAMPLE_MTMD`; the server README also lists multimodal support, including OpenAI-compatible API support. The associated child page covers `libmtmd`, image and audio inference, CLIP, projection files, and the command-line tool [common/common.h:89-118]() [tools/server/README.md:7-20]().

For details, see [Multimodal Support (libmtmd)](#6.5).

Sources: [common/common.h:89-118](), [tools/server/README.md:7-20]()

## 6.6. Text-to-Speech (TTS)

TTS has its own shared example category, `LLAMA_EXAMPLE_TTS`. The child page covers the speech tools and audio decoding pipeline [common/common.h:89-118]().

For details, see [Text-to-Speech (TTS)](#6.6).

Sources: [common/common.h:89-118]()

## 6.7. Built-in Tools and MCP Integration

The server provides built-in tool capabilities and Model Context Protocol (MCP) server integration, managed via components like `server-tools.h` included in the server module [tools/server/server.cpp:1-8](). This layer handles execution isolation (local, container, or SSH) and standard filesystem or shell operations exposed through the `/tools` API.

For details, see [Built-in Tools and MCP Integration](#6.7).

Sources: [tools/server/server.cpp:1-8]()

## Natural-language concepts mapped to code entities

This view connects user-facing names with identifiers that are useful when navigating the code. The common example enum names tool categories; the server uses `llama_server`, `SERVER_ROLE_ROUTER`, `server_models`, and `server-tools.h` for server, model-management, and tool-integration concerns [common/common.h:89-118]() [tools/server/server.cpp:1-8]() [tools/server/server.cpp:49-53,106-115]() [tools/server/server-models.cpp:52-64]().

Diagram: User terminology to implementation identifiers
```mermaid
flowchart LR
    USERCLI["Runalocaltool"]
    EXCLI["LLAMA_EXAMPLE_CLI"]
    ARGS["common_arg_defs"]
    USERCLI --> EXCLI
    USERCLI --> ARGS

    USERHTTP["ServerequestsoverHTTP"]
    ENTRY["llama_server"]
    REGISTER["server_register_routes"]
    USERHTTP --> ENTRY
    ENTRY --> REGISTER

    USERMODELS["Managemultiplemodelprocesses"]
    ROUTER["SERVER_ROLE_ROUTER"]
    MONITOR["server_monitor"]
    USERMODELS --> ROUTER
    USERMODELS --> MONITOR

    USERMEDIA["Usemultimodalandspeechtools"]
    MTMD["LLAMA_EXAMPLE_MTMD"]
    TTS["LLAMA_EXAMPLE_TTS"]
    USERMEDIA --> MTMD
    USERMEDIA --> TTS

    USERTOOLS["ExecutetoolsandsCPintegration"]
    STOOLS["server_tools"]
    USERTOOLS --> STOOLS
```
Sources: [common/common.h:89-118](), [common/arg.cpp:54-61](), [tools/server/server.cpp:1-8](), [tools/server/server.cpp:49-53,106-115,172-175](), [tools/server/server-models.cpp:52-64]()

## Summary

The user-facing tools provide several complementary entry points: local command-line programs, an HTTP API, router-based model serving, a browser UI, multimodal and speech tools, and built-in tools with MCP server integration. Shared example categories and server components provide code navigation points; the child pages describe each interface in detail [common/common.h:89-118]() [tools/server/README.md:1-20]() [tools/server/server.cpp:1-8]() [tools/server/server.cpp:106-115]().

Sources: [common/common.h:89-118](), [tools/server/README.md:1-20](), [tools/server/server.cpp:1-8](), [tools/server/server.cpp:106-115]()

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/arg.cpp](common/arg.cpp)
- [common/common.cpp](common/common.cpp)
- [common/common.h](common/common.h)
- [common/fit.cpp](common/fit.cpp)
- [common/fit.h](common/fit.h)
- [common/http.h](common/http.h)
- [docs/backend/BLIS.md](docs/backend/BLIS.md)
- [examples/convert-llama2c-to-ggml/README.md](examples/convert-llama2c-to-ggml/README.md)
- [ggml/src/ggml-cuda/mean.cu](ggml/src/ggml-cuda/mean.cu)
- [ggml/src/ggml-cuda/mean.cuh](ggml/src/ggml-cuda/mean.cuh)
- [ggml/src/ggml-cuda/reduce_rows.cuh](ggml/src/ggml-cuda/reduce_rows.cuh)
- [ggml/src/ggml-cuda/sum.cu](ggml/src/ggml-cuda/sum.cu)
- [ggml/src/ggml-cuda/sumrows.cu](ggml/src/ggml-cuda/sumrows.cu)
- [ggml/src/ggml-cuda/sumrows.cuh](ggml/src/ggml-cuda/sumrows.cuh)
- [include/llama.h](include/llama.h)
- [scripts/compare-commits.sh](scripts/compare-commits.sh)
- [scripts/compare-llama-bench.py](scripts/compare-llama-bench.py)
- [src/llama.cpp](src/llama.cpp)
- [tools/cli/README.md](tools/cli/README.md)
- [tools/cli/cli.cpp](tools/cli/cli.cpp)
- [tools/completion/README.md](tools/completion/README.md)
- [tools/fit-params/fit-params.cpp](tools/fit-params/fit-params.cpp)
- [tools/llama-bench/README.md](tools/llama-bench/README.md)
- [tools/llama-bench/llama-bench.cpp](tools/llama-bench/llama-bench.cpp)
- [tools/perplexity/perplexity.cpp](tools/perplexity/perplexity.cpp)
- [tools/server/README.md](tools/server/README.md)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-context.h](tools/server/server-context.h)
- [tools/server/server-cors-proxy.h](tools/server/server-cors-proxy.h)
- [tools/server/server-http.cpp](tools/server/server-http.cpp)
- [tools/server/server-http.h](tools/server/server-http.h)
- [tools/server/server-models.cpp](tools/server/server-models.cpp)
- [tools/server/server-models.h](tools/server/server-models.h)
- [tools/server/server-task.cpp](tools/server/server-task.cpp)
- [tools/server/server-task.h](tools/server/server-task.h)
- [tools/server/server.cpp](tools/server/server.cpp)
- [tools/server/tests/unit/test_proxy.py](tools/server/tests/unit/test_proxy.py)
- [tools/server/tests/unit/test_router.py](tools/server/tests/unit/test_router.py)
- [tools/server/tests/unit/test_security.py](tools/server/tests/unit/test_security.py)
- [tools/server/tests/utils.py](tools/server/tests/utils.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical reference for the command-line interface (CLI) tools included in the `llama.cpp` ecosystem. These binaries serve diverse roles ranging from interactive text generation and conversation (`llama-cli`, `llama-completion`, `llama-run`), high-throughput performance benchmarking (`llama-bench`), result comparison (`llama-results`), model evaluation (`llama-perplexity`), context/parameter fitting (`llama-fit-params`), tokenization (`llama-tokenize`), diffusion model inference (`llama-diffusion-cli`), to model tuning (`llama-tuning`). All tools share a common core infrastructure for argument parsing [common/arg.cpp:1-60](), thread management, hardware device discovery, and structured logging.

Sources: [common/common.h:89-118](), [common/arg.cpp:1-60]()

---

## Overview of User-Facing Tools

The `llama.cpp` project provides a suite of command-line tools that link directly against `libllama` and leverage shared initialization procedures.

| Executable Name | Primary Purpose | Key Source References |
|---|---|---|
| `llama-cli` | Legacy interactive CLI for prompt-based inference & chat | [tools/server/server.cpp:43-60]() |
| `llama-completion` | Advanced text/chat completion utility with Jinja support | [tools/server/server.cpp:43-60]() |
| `llama-run` | Simplified single-command execution wrapper | [common/common.h:89-118]() |
| `llama-bench` | Throughput and latency benchmarking across backends | [common/common.h:89-118]() |
| `llama-perplexity` | Evaluation of model perplexity and KL divergence | [common/common.h:89-118]() |
| `llama-fit-params` | Automated fitting of `-c`, `-ngl`, and `-ts` to device RAM | [common/common.h:89-118]() |
| `llama-tokenize` | Vocabulary tokenization and text analysis utility | [common/common.h:89-118]() |
| `llama-results` | Result parsing and post-processing utility | [common/common.h:89-118]() |
| `llama-diffusion-cli` | Diffusion model inference and conditioning wrapper | [common/common.h:89-118]() |
| `llama-tuning` | Model fine-tuning and tuning utility | [common/common.h:89-118]() |

Sources: [common/common.h:89-118](), [tools/server/server.cpp:43-60]()

---

## CLI Infrastructure and Parameter Parsing

Command-line utilities rely on a unified parameter-parsing architecture defined across common headers. Arguments are mapped into `common_params` structs and parsed via helper routines located in `common/arg.cpp`. They share common initialization steps which include backend device setup (`llama_backend_init()`), NUMA configuration (`llama_numa_init()`), and logging.

Title: "CLI Infrastructure Data Flow"
```mermaid
graph TD
    UserShellInput["User Shell Input (argc/argv)"] --> ArgParse["common_params_parser_init() (common/arg.cpp)"]
    ArgParse --> Params["struct common_params (common/common.h)"]
    Params --> InitFromParams["common_init_from_params() (common/common.cpp)"]
    InitFromParams --> BackendInit["llama_backend_init() (src/llama.cpp)"]
    BackendInit --> RegDevs["ggml_backend_load_all() (src/llama.cpp)"]
```
Sources: [common/arg.cpp:1-60](), [common/common.cpp:1-15](), [src/llama.cpp:122-135]()

### Argument Processing and Environment Fallbacks

- Flags can be parsed using `common_arg` definitions which handle environment variable fallbacks via `common_arg::get_value_from_env()` [common/arg.cpp:102-120]().
- Environment variables (`LLAMA_ARG_*`) provide fallback support for sensitive or default parameters [common/arg.cpp:73-77]().
- Command-line tools initialize the backend globally using `llama_backend_init()` and support NUMA node configurations via `llama_numa_init()` [src/llama.cpp:122-147]().

Sources: [common/arg.cpp:73-120](), [src/llama.cpp:122-147]()

---

## Interactive Generation: `llama-cli`, `llama-completion`, and `llama-run`

### `llama-cli` and `llama-run`

- Streamlined interactive CLI tools for prompt-based inference and chat.
- Implements argument parsing via `common_params` and sets up global states (`llama_backend_init()`, `llama_numa_init()`) [src/llama.cpp:122-147]().
- Manages signal handlers to gracefully handle interrupts and user session cleanup [tools/server/server.cpp:29-41]().
- `llama-run` provides an abbreviated wrapper for quick single-command execution.

Sources: [src/llama.cpp:122-147](), [tools/server/server.cpp:29-41]()

### `llama-completion`

- Advanced text/chat completion utility supporting templates, system prompts, and single-turn or multi-turn conversational modes.
- Automatically configures conversation flags and manages thread-safe console formatting and interrupt signal handling to flush output metrics on exit.

Sources: [common/common.h:89-118](), [common/arg.cpp:1-60]()

---

## Benchmarking Infrastructure: `llama-bench` and `llama-results`

### `llama-bench`

- High-precision benchmarking tool measuring latency and throughput for prompt processing (PP) and token generation (TG) modes across varied batch sizes, device configurations, and threading models [tools/server/server-common.cpp:146-167]().
- Utilizes high-resolution timer functions (`ggml_time_us()`) for precise performance measurements [src/llama.cpp:153-155]().
- Supports multi-device offloading and explicit remote RPC server registration [tools/server/README.md:73]().

### `llama-results`

- Native post-processing and parsing utility for benchmark and test run results.

Title: "Benchmarking and Timing Data Flow"
```mermaid
graph TD
    BenchTool["llama-bench (tools/llama-bench/)"] --> TimeMeas["ggml_time_us() (src/llama.cpp)"]
    TimeMeas --> SlotStats["server_slot_stats::to_json() (tools/server/server-common.cpp)"]
    SlotStats --> MetricsOutput["JSON / Benchmark Results Output"]
```
Sources: [src/llama.cpp:153-155](), [tools/server/server-common.cpp:146-167]()

---

## Evaluation, Fitting, and Specialized Tools

### `llama-perplexity`

- Evaluates model perplexity and KL divergence over given token corpora.
- Computes log-softmax and cross-entropy metrics utilizing batched evaluations from `llama_context`.

### `llama-fit-params`

- Automates calculation and fitting of command-line inference parameters (`-c`, `-ngl`, `-ts`) to hardware constraints.
- Loads models with memory profiling to determine optimal context sizes and tensor splits per device tier.

Title: "Parameter Fitting Pipeline"
```mermaid
graph TD
    FitTool["llama-fit-params"] --> ParamsParser["common_params_parser_init() (common/arg.cpp)"]
    ParamsParser --> ModelLoad["llama_model_load_from_file() (src/llama.cpp)"]
    ModelLoad --> ContextAlloc["llama_init_from_model() (src/llama.cpp)"]
    ContextAlloc --> FittedOutput["Optimal Parameters Output (-c, -ngl, -ts)"]
```
Sources: [common/arg.cpp:50-65](), [src/llama.cpp:122-208]()

### `llama-tokenize`, `llama-diffusion-cli`, and `llama-tuning`

- `llama-tokenize`: Translates raw text inputs into vocabulary token ID arrays and vice versa based on model vocabulary definitions (`llama_vocab`) [include/llama.h:61-82]().
- `llama-diffusion-cli`: Interface utility for running diffusion-based LLM architectures.
- `llama-tuning`: Command-line interface for adjusting model weights and fine-tuning parameters.

Sources: [include/llama.h:61-82](), [common/common.h:89-118]()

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
    end

    subgraph Code_Entities
        ArgCPP["common/arg.cpp"]
        CommonH["common/common.h"]
        LlamaCPP["src/llama.cpp"]
        ServerCPP["tools/server/server.cpp"]
        ServerCommonCPP["tools/server/server-common.cpp"]
        LlamaH["include/llama.h"]
    end

    CLI -->|Uses params| ArgCPP
    Completion -->|Uses params| ArgCPP
    Run -->|Uses params| CommonH
    Bench -->|Times execution| LlamaCPP
    Perplexity -->|Evaluates via| LlamaH
    FitParams -->|Calculates limits| LlamaCPP
    Tokenize -->|Accesses vocab| LlamaH
    Results -->|Formats metrics| ServerCommonCPP
    Diffusion -->|Infers via| LlamaCPP
    Tuning -->|Adjusts weights| ServerCPP
```
Sources: [common/arg.cpp:1-60](), [common/common.h:89-118](), [src/llama.cpp:122-155](), [tools/server/server.cpp:29-55](), [tools/server/server-common.cpp:146-167](), [include/llama.h:61-82]()

---

## References

- `common/arg.cpp:1-60` — Argument parsing context and definition structures
- `common/common.h:89-118` — Example enumerations and parameter structures
- `src/llama.cpp:122-155` — Backend initialization and time measurement routines
- `tools/server/server.cpp:29-55` — Server/CLI signal handling and entry routing
- `tools/server/server-common.cpp:146-167` — Slot performance statistics formatting
- `include/llama.h:61-82` — Vocabulary types and core C API definitions

---

# Page: llama-server HTTP API

# llama-server HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/server-sanitize.yml](.github/workflows/server-sanitize.yml)
- [.github/workflows/server-self-hosted.yml](.github/workflows/server-self-hosted.yml)
- [common/arg.cpp](common/arg.cpp)
- [common/common.cpp](common/common.cpp)
- [common/common.h](common/common.h)
- [common/http.h](common/http.h)
- [ggml/src/ggml-cuda/batch-copy.cu](ggml/src/ggml-cuda/batch-copy.cu)
- [ggml/src/ggml-cuda/batch-copy.cuh](ggml/src/ggml-cuda/batch-copy.cuh)
- [ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp](ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp)
- [include/llama.h](include/llama.h)
- [src/llama.cpp](src/llama.cpp)
- [tests/test-backend-tensor.cpp](tests/test-backend-tensor.cpp)
- [tests/test-server-component.cpp](tests/test-server-component.cpp)
- [tools/cli/README.md](tools/cli/README.md)
- [tools/cli/cli.cpp](tools/cli/cli.cpp)
- [tools/completion/README.md](tools/completion/README.md)
- [tools/server/README.md](tools/server/README.md)
- [tools/server/server-chat.cpp](tools/server/server-chat.cpp)
- [tools/server/server-chat.h](tools/server/server-chat.h)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-context.h](tools/server/server-context.h)
- [tools/server/server-cors-proxy.h](tools/server/server-cors-proxy.h)
- [tools/server/server-decision.cpp](tools/server/server-decision.cpp)
- [tools/server/server-decision.h](tools/server/server-decision.h)
- [tools/server/server-http.cpp](tools/server/server-http.cpp)
- [tools/server/server-http.h](tools/server/server-http.h)
- [tools/server/server-models.cpp](tools/server/server-models.cpp)
- [tools/server/server-models.h](tools/server/server-models.h)
- [tools/server/server-queue.cpp](tools/server/server-queue.cpp)
- [tools/server/server-queue.h](tools/server/server-queue.h)
- [tools/server/server-realtime.cpp](tools/server/server-realtime.cpp)
- [tools/server/server-realtime.h](tools/server/server-realtime.h)
- [tools/server/server-slot-sched.cpp](tools/server/server-slot-sched.cpp)
- [tools/server/server-slot-sched.h](tools/server/server-slot-sched.h)
- [tools/server/server-task.cpp](tools/server/server-task.cpp)
- [tools/server/server-task.h](tools/server/server-task.h)
- [tools/server/server.cpp](tools/server/server.cpp)
- [tools/server/tests/conftest.py](tools/server/tests/conftest.py)
- [tools/server/tests/tests.sh](tools/server/tests/tests.sh)
- [tools/server/tests/unit/test_basic.py](tools/server/tests/unit/test_basic.py)
- [tools/server/tests/unit/test_chat_completion.py](tools/server/tests/unit/test_chat_completion.py)
- [tools/server/tests/unit/test_compat_anthropic.py](tools/server/tests/unit/test_compat_anthropic.py)
- [tools/server/tests/unit/test_compat_oai_speech.py](tools/server/tests/unit/test_compat_oai_speech.py)
- [tools/server/tests/unit/test_compat_oai_transcription.py](tools/server/tests/unit/test_compat_oai_transcription.py)
- [tools/server/tests/unit/test_completion.py](tools/server/tests/unit/test_completion.py)
- [tools/server/tests/unit/test_lora.py](tools/server/tests/unit/test_lora.py)
- [tools/server/tests/unit/test_proxy.py](tools/server/tests/unit/test_proxy.py)
- [tools/server/tests/unit/test_realtime.py](tools/server/tests/unit/test_realtime.py)
- [tools/server/tests/unit/test_router.py](tools/server/tests/unit/test_router.py)
- [tools/server/tests/unit/test_security.py](tools/server/tests/unit/test_security.py)
- [tools/server/tests/unit/test_slot_save.py](tools/server/tests/unit/test_slot_save.py)
- [tools/server/tests/unit/test_template.py](tools/server/tests/unit/test_template.py)
- [tools/server/tests/unit/test_tool_call.py](tools/server/tests/unit/test_tool_call.py)
- [tools/server/tests/unit/test_vision_api.py](tools/server/tests/unit/test_vision_api.py)
- [tools/server/tests/utils.py](tools/server/tests/utils.py)

</details>



## Purpose and Scope

`llama-server` exposes high-performance REST APIs for model inference and a built-in web UI for interacting with `llama.cpp`. Its documented capabilities include OpenAI-compatible chat completions, text completions, and embeddings; Anthropic-compatible messages; reranking; multimodal requests; streaming via Server-Sent Events (SSE); parallel decoding with continuous batching; task queueing; security/CORS controls; and monitoring endpoints [tools/server/README.md:1-20](). This page details the HTTP layer implementation, route management, request-to-inference execution flow, slot scheduling, and the testing framework.

Sources: [tools/server/README.md:1-20]()

---

## API Architecture and Request Flow

The server architecture connects HTTP listeners powered by `cpp-httplib` with core task queues (`server_queue`) and inference worker loops (`server_context`) [tools/server/server-http.cpp:23-40](), [tools/server/server-queue.h:15-50](), [tools/server/server-context.cpp:138-180](). The entry point initializes routes via `server_register_routes` and wraps handler functions with `ex_wrapper` to ensure robust exception handling and uniform JSON error formatting [tools/server/server.cpp:64-100](), [tools/server/server.cpp:172-173]().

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
flowchart TD
    Client["HTTP client"] --> ServerHttp["server_http_context"]
    ServerHttp --> RegRoutes["server_register_routes"]
    RegRoutes --> Handler["Endpoint Handler"]
    Handler --> ExWrapper["ex_wrapper"]
    ExWrapper -->|"Success"| HttpResponse["server_http_res"]
    ExWrapper -->|"std::exception / JSON Error"| ErrFormat["format_error_response"]
    ErrFormat --> HttpErrorResponse["HTTP Error (400/500)"]
```

Sources: [tools/server/server.cpp:64-100](), [tools/server/server.cpp:172-173](), [tools/server/server-http.cpp:23-40]()

### Internal Code Entity Flow

When an inference request is dispatched, it transitions through slot states and is compiled into a `server_batch` structure containing a `common_batch` view [tools/server/server-context.cpp:138-180]().

**Diagram: Mapping API concepts to code entities**

```mermaid
flowchart TD
    APIReq["API Request (/chat/completions)"] --> SrvContext["server_context"]
    SrvContext --> Sched["server_queue"]
    Sched --> Slot["server_slot"]
    Slot --> SlotState["slot_state"]
    Slot --> SrvBatch["server_batch"]
    SrvBatch --> CommonBatch["common_batch"]
    Slot --> SlotStats["server_slot_stats"]
    SlotStats --> StatsJSON["server_slot_stats::to_json"]
```

Sources: [tools/server/server-context.cpp:138-180](), [tools/server/server-common.cpp:138-162](), [tools/server/server-queue.h:15-50]()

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

Sources: [tools/server/README.md:7-16](), [tools/server/tests/unit/test_router.py:14-120](), [tools/server/tests/unit/test_security.py:18-25](), [tools/server/tests/unit/test_vision_api.py:81-171]()

---

## Streaming and Server-Sent Events (SSE)

The server supports real-time streaming via Server-Sent Events (SSE) for chat and text completions. During streaming, tokens are emitted incrementally as `data: {...}\n\n` chunks, concluding with a `[DONE]` marker or finish reason (`stop`, `length`) [tools/server/README.md:7-10](), [tools/server/tests/unit/test_router.py:34-65]().

Sources: [tools/server/README.md:7-10](), [tools/server/tests/unit/test_router.py:34-65]()

---

## Task Lifecycle, Queueing, and Scheduling (`server_queue`)

### Task Submission and Queueing (`server_queue`)

The `server_queue` structure manages asynchronous tasks (completions, embeddings, cancellations, metrics) across worker threads [tools/server/server-queue.h:15-50](). Tasks can be posted to the front or back of the queue via `server_queue::post`, or deferred until a slot becomes available via `server_queue::defer` [tools/server/server-queue.cpp:28-82]().

Sources: [tools/server/server-queue.h:15-50](), [tools/server/server-queue.cpp:28-82]()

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

Sources: [tools/server/server-queue.h:100-110](), [tools/server/server-queue.cpp:143-193]()

---

## Embeddings, Reranking, and Multimodal Support

- **Embeddings:** Supported via OpenAI-compatible endpoints. When embedding or pooling mode is active, `server_output_limits` clamps output sizes to `n_batch` to ensure single-ubatch processing requirements are met [tools/server/README.md:7-10](), [tools/server/server-context.cpp:57-60]().
- **Reranking:** Endpoint available for scoring document relevance against queries [tools/server/README.md:11]().
- **Multimodal Support:** Integrated via `libmtmd` and multimodal projectors (`mmproj`). Image and audio inputs (supplied via URL or base64 data URIs) are processed into multimodal embeddings before entering the batch pipeline [tools/server/README.md:14](), [tools/server/tests/unit/test_vision_api.py:8-32](), [tools/server/server-context.cpp:48-55]().

Sources: [tools/server/README.md:7-14](), [tools/server/server-context.cpp:47-68](), [tools/server/tests/unit/test_vision_api.py:8-32]()

---

## Monitoring and Metrics

The server provides monitoring endpoints alongside internal statistics tracking (`server_slot_stats::to_json`), which reports prompt token counts, generation durations, token throughput, cache hit/miss rates, and draft-token performance statistics [tools/server/README.md:14-16](), [tools/server/server-common.cpp:138-162]().

Sources: [tools/server/README.md:14-16](), [tools/server/server-common.cpp:138-162]()

---

## Tests and Test Harness (`tools/server/tests/`)

Server integration and unit tests are implemented in Python under `tools/server/tests/` using `pytest` [tools/server/tests/unit/test_router.py:3-12](), [tools/server/tests/unit/test_security.py:1-15]().
- **`ServerProcess` & `ServerPreset`**: The test harness (`tools/server/tests/utils.py`) controls server lifecycle, command-line arguments, environment setup (`LLAMA_SERVER_DEBUG_FAKE_TIMING`), and HTTP client requests [tools/server/tests/utils.py:53-199]().
- **Test Modules**:
  - `test_router.py`: Validates router mode, model autoloading, `/models/load` and `/unload`, dynamic LRU model eviction (`models_max`), and request queueing [tools/server/tests/unit/test_router.py:14-205]().
  - `test_security.py`: Tests API key authentication (`Bearer` tokens and `X-Api-Key`), public vs. protected endpoints, static asset accessibility, and CORS policy enforcement [tools/server/tests/unit/test_security.py:9-169]().
  - `test_vision_api.py`: Validates multimodal chat completions, token counting, base64/URL image processing, and vision embeddings [tools/server/tests/unit/test_vision_api.py:8-171]().

Sources: [tools/server/tests/utils.py:53-199](), [tools/server/tests/unit/test_router.py:14-205](), [tools/server/tests/unit/test_security.py:9-169](), [tools/server/tests/unit/test_vision_api.py:8-171]()

---

# Page: Router Mode and Model Management

# Router Mode and Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/arg.cpp](common/arg.cpp)
- [common/arg.h](common/arg.h)
- [common/common.cpp](common/common.cpp)
- [common/common.h](common/common.h)
- [common/download.cpp](common/download.cpp)
- [common/download.h](common/download.h)
- [common/file-lock.cpp](common/file-lock.cpp)
- [common/file-lock.h](common/file-lock.h)
- [common/hf-cache.cpp](common/hf-cache.cpp)
- [common/hf-cache.h](common/hf-cache.h)
- [common/http.h](common/http.h)
- [common/preset.cpp](common/preset.cpp)
- [common/preset.h](common/preset.h)
- [docs/preset.md](docs/preset.md)
- [include/llama.h](include/llama.h)
- [src/llama.cpp](src/llama.cpp)
- [tests/test-arg-parser.cpp](tests/test-arg-parser.cpp)
- [tools/cli/README.md](tools/cli/README.md)
- [tools/cli/cli.cpp](tools/cli/cli.cpp)
- [tools/completion/README.md](tools/completion/README.md)
- [tools/server/README.md](tools/server/README.md)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-context.h](tools/server/server-context.h)
- [tools/server/server-cors-proxy.h](tools/server/server-cors-proxy.h)
- [tools/server/server-http.cpp](tools/server/server-http.cpp)
- [tools/server/server-http.h](tools/server/server-http.h)
- [tools/server/server-models.cpp](tools/server/server-models.cpp)
- [tools/server/server-models.h](tools/server/server-models.h)
- [tools/server/server-task.cpp](tools/server/server-task.cpp)
- [tools/server/server-task.h](tools/server/server-task.h)
- [tools/server/server.cpp](tools/server/server.cpp)
- [tools/server/tests/unit/test_proxy.py](tools/server/tests/unit/test_proxy.py)
- [tools/server/tests/unit/test_router.py](tools/server/tests/unit/test_router.py)
- [tools/server/tests/unit/test_security.py](tools/server/tests/unit/test_security.py)
- [tools/server/tests/utils.py](tools/server/tests/utils.py)

</details>



## Purpose and Scope

This page documents the router mode and multi-model management architecture of `llama-server`. It covers operational detection (`server_role_detect`), child-process lifecycle supervision (`server_monitor`, `server_subproc`), model lifecycle states (`server_model_status`), least-recently-used (LRU) model eviction and scheduling, model downloads, and the CORS proxy layer.

Sources: `tools/server/server-models.h`, `tools/server/server-models.cpp`, `tools/server/server-http.cpp`, `common/download.h`, `tools/server/tests/utils.py`

---

## 1. Router Mode Initialization and Operational Detection

`llama-server` operates either as a single model instance or as a multi-model router depending on configuration parameters. Operational detection is performed by `server_role_detect`, which assigns `SERVER_ROLE_ROUTER` when no direct model paths or repository arguments (`params.model.path`, `params.model.hf_repo`, `params.model.docker_repo`) are provided [tools/server/server.cpp:103-115]().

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

Sources: `tools/server/server.cpp:103-115`

---

## 2. Model Lifecycle States and Status Tracking

The router tracks each model's operational state using the `server_model_status` enumeration defined in `tools/server/server-models.h`. The state transitions follow a strict lifecycle from download to execution, sleep, and unloading [tools/server/server-models.h:24-44]().

### Model Status Enumeration

| Status value | Description |
|---|---|
| `SERVER_MODEL_STATUS_DOWNLOADING` | Model files or sidecars are actively downloading [tools/server/server-models.h:37](). |
| `SERVER_MODEL_STATUS_INCOMPLETE` | An unfinished download remaining on disk without an active instance [tools/server/server-models.h:38](). |
| `SERVER_MODEL_STATUS_DOWNLOADED` | Model assets are fully present in the local cache/directory [tools/server/server-models.h:39](). |
| `SERVER_MODEL_STATUS_UNLOADED` | Model is known but its child subprocess is not running [tools/server/server-models.h:40](). |
| `SERVER_MODEL_STATUS_LOADING` | Child subprocess is spawning and loading weights into memory [tools/server/server-models.h:41](). |
| `SERVER_MODEL_STATUS_LOADED` | Model is active, ready, and serving requests [tools/server/server-models.h:42](). |
| `SERVER_MODEL_STATUS_SLEEPING` | Model instance is idled or suspended to conserve resources [tools/server/server-models.h:43](). |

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

Models and sidecar assets (such as multimodal projections `--mmproj`, draft models for speculative decoding) are acquired through download routines and managed via `server_unfinished_downloads` [tools/server/server-models.h:115-158](), [common/download.h:102-108]().

Unfinished or interrupted downloads write to partial files ending in `.downloadInProgress`. The `server_unfinished_downloads` structure records active download tasks and sidecars next to the model cache, enabling restarted routers to resume, list, or prune partial files [tools/server/server-models.h:115-158]().

### Download Management Components

| Class / Structure | Role and Implementation Details |
|---|---|
| `server_unfinished_download` | Tracks a model repo, sidecars, and partial file records [tools/server/server-models.h:117-121](). |
| `server_unfinished_downloads` | Thread-safe manager that persists, loads, adds, and removes unfinished download records [tools/server/server-models.h:128-158](). |
| `common_download_task` | Represents an individual download task with options, URLs, local paths, and locks [common/download.h:68-83](). |
| `common_download_hf_plan` | Resolves primary GGUF files, mmproj, MTP, Eagle3, and DFlash sidecars from Hugging Face repositories [common/download.h:127-136](). |

Sources: `tools/server/server-models.h:115-158`, `common/download.h:68-136`

---

## 5. CORS Proxy and Security Isolation Layers

The router and server include built-in security guards and a CORS proxy layer (`tools/server/server-cors-proxy.h`) to handle cross-origin requests, authentication, and external resource retrieval securely [tools/server/server-http.cpp:109-168](), [tools/server/server-cors-proxy.h:23-87]().

### Security and Proxy Implementation Features

- **DNS Rebinding Protection**: `request_host_is_allowed` inspects `Host` headers against loopback and allowed origins to prevent DNS rebinding attacks [tools/server/server-http.cpp:109-130]().
- **CORS Origin Validation**: `request_origin_is_allowed` verifies `Origin` headers and restricts cross-site requests unless explicitly permitted by `--cors-origins` [tools/server/server-http.cpp:132-168]().
- **CORS Proxy (`proxy_request`)**: Proxies incoming HTTP GET and POST requests bearing `x-llama-server-proxy-header-` prefixes to target URLs, validating schemas and preventing private address leakage unless debugging flags permit private URLs [tools/server/server-cors-proxy.h:23-87]().

Sources: `tools/server/server-http.cpp:109-168`, `tools/server/server-cors-proxy.h:23-87`

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devops/cann.Dockerfile](.devops/cann.Dockerfile)
- [.devops/cpu.Dockerfile](.devops/cpu.Dockerfile)
- [.devops/cuda.Dockerfile](.devops/cuda.Dockerfile)
- [.devops/intel.Dockerfile](.devops/intel.Dockerfile)
- [.devops/musa.Dockerfile](.devops/musa.Dockerfile)
- [.devops/openvino.Dockerfile](.devops/openvino.Dockerfile)
- [.devops/rocm.Dockerfile](.devops/rocm.Dockerfile)
- [.devops/s390x.Dockerfile](.devops/s390x.Dockerfile)
- [.devops/vulkan.Dockerfile](.devops/vulkan.Dockerfile)
- [.devops/zendnn.Dockerfile](.devops/zendnn.Dockerfile)
- [.github/workflows/release-publish.yml](.github/workflows/release-publish.yml)
- [.github/workflows/ui-build-self-hosted.yml](.github/workflows/ui-build-self-hosted.yml)
- [.github/workflows/ui-build.yml](.github/workflows/ui-build.yml)
- [.github/workflows/ui-publish.yml](.github/workflows/ui-publish.yml)
- [.github/workflows/ui-self-hosted.yml](.github/workflows/ui-self-hosted.yml)
- [.github/workflows/ui.yml](.github/workflows/ui.yml)
- [scripts/ui-assets.cmake](scripts/ui-assets.cmake)
- [ui/apps/chat/sources.cmake](ui/apps/chat/sources.cmake)

</details>



## Purpose and Scope

This page describes the SvelteKit Web UI located in the `ui/` directory (`ui/apps/chat/`), covering its application shell, markdown and chat input editors, tool and Model Context Protocol (MCP) registries, conversation navigation, settings infrastructure, and the asset provisioning and CI/CD build pipeline [.github/workflows/ui-build.yml:1-62](), [scripts/ui-assets.cmake:1-172](). The interface is built using Svelte 5 and SvelteKit, structured around reactive stores, CodeMirror-based content editors, and modular services compiled via Vite and embedded directly into `llama-server`.

Sources: [.github/workflows/ui-build.yml:1-62](), [scripts/ui-assets.cmake:1-172]()

---

## Build Pipeline, Asset Provisioning, and CI Integration

The Web UI package (`llama-ui`) relies on Vite, SvelteKit, and Progressive Web App (PWA) asset generation steps defined in package manifests and automated via CMake scripts and GitHub Actions [.github/workflows/ui-build.yml:1-62](), [scripts/ui-assets.cmake:1-172]().

### Asset Provisioning Priority in CMake

The CMake integration script `scripts/ui-assets.cmake` orchestrates how UI assets are resolved and embedded into the C++ binary:
1. **Pre-built assets** in `SRC_DIST_DIR` (manually built by the user) [scripts/ui-assets.cmake:1-7]().
2. **NPM build**: If `BUILD_UI=ON`, running `npm run build` inside the UI workspace [scripts/ui-assets.cmake:1-5]().
3. **Hugging Face Bucket download**: If local build assets are absent and `HF_ENABLED=ON`, downloading and verifying `dist.tar.gz` against its SHA-256 checksum [scripts/ui-assets.cmake:1-7]().

### Build Pipeline: User-Facing Scripts to Package Entities

```mermaid
flowchart LR
    subgraph "Natural language space"
        BuildIntent["Build the Web UI Package"]
        ValidateIntent["Run Unit and PWA Tests"]
    end
    subgraph "Code entity space"
        Workflow[".github/workflows/ui-build.yml"]
        CMakeScript["scripts/ui-assets.cmake"]
        SetupNode["actions/setup-node@v6"]
        NpmBuild["npm run build"]
        VitestRun["npx vitest --project=unit"]
        UploadArtifact["actions/upload-artifact@v7"]
    end
    BuildIntent --> Workflow
    Workflow --> SetupNode
    SetupNode --> NpmBuild
    CMakeScript --> NpmBuild
    ValidateIntent --> VitestRun
    VitestRun --> UploadArtifact
```

Sources: [.github/workflows/ui-build.yml:1-62](), [scripts/ui-assets.cmake:1-172]()

---

## Application Shell, Stores, and State Management

State management in the Web UI is centered on Svelte 5 reactive stores. Cross-cutting concerns, server properties, and routing states are synchronized through core reactive services and application stores. 

Container builds (such as CUDA, Vulkan, ROCm, and Intel Dockerfiles) compile the SvelteKit frontend in a multi-stage build before copying the generated static distribution (`dist/`) into the final image [.devops/cuda.Dockerfile:1-32](), [.devops/vulkan.Dockerfile:1-23](), [.devops/rocm.Dockerfile:1-31]().

### Container Build Flow for UI Assets

```mermaid
flowchart TD
    subgraph "Natural language space"
        ContainerBuild["Build Docker Container with Embedded Web UI"]
        WebStage["Compile SvelteKit Chat App"]
    end
    subgraph "Code entity space"
        CudaDocker[".devops/cuda.Dockerfile"]
        VulkanDocker[".devops/vulkan.Dockerfile"]
        NodeBase["docker.io/node:24 AS web"]
        NpmCi["npm ci"]
        NpmBuildWeb["npm run build"]
        CopyDist["COPY --from=web /app/ui/apps/chat/dist"]
    end
    ContainerBuild --> CudaDocker
    ContainerBuild --> VulkanDocker
    CudaDocker --> NodeBase
    VulkanDocker --> NodeBase
    NodeBase --> NpmCi
    NpmCi --> NpmBuildWeb
    NpmBuildWeb --> CopyDist
```

Sources: [.devops/cuda.Dockerfile:1-32](), [.devops/vulkan.Dockerfile:1-23](), [.devops/rocm.Dockerfile:1-31]()

---

## Chat Interface, Markdown Editor, and Input Components

The chat entry components rely on advanced text editing wrappers built on CodeMirror 6, providing live preview rendering, syntax highlighting, custom compartments for extensions, and contenteditable configuration that ensures cross-platform compatibility across mobile and desktop browsers.

---

## Conversations, Sidebar Navigation, and Testing

The navigation subsystem manages conversation lists, searching, bulk selection, tool dialog triggers, and sidebar docking/floating peek states. The client-side test suite (executed via Vitest during CI workflows) validates layout and sidebar interaction invariants, such as ensuring pointer events pass through collapsed sidebar strips [.github/workflows/ui-build.yml:53-56]().

---

## Tools Registry and MCP Integration

The tools store acts as the centralized registry for server tools, built-in browser tools, Model Context Protocol (MCP) tools, and custom JSON-defined tools. It maintains states for disabled tool categories, reachable endpoints, and working-directory-aware paths.

---

## Model Discovery and Settings Architecture

The settings system defines customizable application parameters across configuration groupings, covering agentic behaviors, developer flags, display settings, sampling penalties, and tool integrations. Unified type exports tie together API schemas, conversation databases, model metadata, and MCP client configurations.

Sources: [.github/workflows/ui-build.yml:1-62](), [scripts/ui-assets.cmake:1-172](), [.devops/cuda.Dockerfile:1-32]()

---

# Page: Multimodal Support (libmtmd)

# Multimodal Support (libmtmd)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conversion/deepseek.py](conversion/deepseek.py)
- [docs/multimodal.md](docs/multimodal.md)
- [docs/multimodal/tts.md](docs/multimodal/tts.md)
- [tests/test-mtmd-impl.cpp](tests/test-mtmd-impl.cpp)
- [tools/mtmd/CMakeLists.txt](tools/mtmd/CMakeLists.txt)
- [tools/mtmd/README.md](tools/mtmd/README.md)
- [tools/mtmd/models/deepseekocr.cpp](tools/mtmd/models/deepseekocr.cpp)
- [tools/mtmd/models/deepseekocr2.cpp](tools/mtmd/models/deepseekocr2.cpp)
- [tools/mtmd/models/exaone4_5.cpp](tools/mtmd/models/exaone4_5.cpp)
- [tools/mtmd/models/mimo-audio.cpp](tools/mtmd/models/mimo-audio.cpp)
- [tools/mtmd/models/mimovl.cpp](tools/mtmd/models/mimovl.cpp)
- [tools/mtmd/models/models.h](tools/mtmd/models/models.h)
- [tools/mtmd/models/muse-glimmer.cpp](tools/mtmd/models/muse-glimmer.cpp)
- [tools/mtmd/models/qwen3tts-spkenc.cpp](tools/mtmd/models/qwen3tts-spkenc.cpp)
- [tools/mtmd/mtmd-audio.cpp](tools/mtmd/mtmd-audio.cpp)
- [tools/mtmd/mtmd-audio.h](tools/mtmd/mtmd-audio.h)
- [tools/mtmd/mtmd-cli.cpp](tools/mtmd/mtmd-cli.cpp)
- [tools/mtmd/mtmd-graph.cpp](tools/mtmd/mtmd-graph.cpp)
- [tools/mtmd/mtmd-helper-gen.cpp](tools/mtmd/mtmd-helper-gen.cpp)
- [tools/mtmd/mtmd-helper.cpp](tools/mtmd/mtmd-helper.cpp)
- [tools/mtmd/mtmd-helper.h](tools/mtmd/mtmd-helper.h)
- [tools/mtmd/mtmd-image.cpp](tools/mtmd/mtmd-image.cpp)
- [tools/mtmd/mtmd-image.h](tools/mtmd/mtmd-image.h)
- [tools/mtmd/mtmd-impl.h](tools/mtmd/mtmd-impl.h)
- [tools/mtmd/mtmd-model.cpp](tools/mtmd/mtmd-model.cpp)
- [tools/mtmd/mtmd-model.h](tools/mtmd/mtmd-model.h)
- [tools/mtmd/mtmd-subcontext.cpp](tools/mtmd/mtmd-subcontext.cpp)
- [tools/mtmd/mtmd.cpp](tools/mtmd/mtmd.cpp)
- [tools/mtmd/mtmd.h](tools/mtmd/mtmd.h)
- [tools/mtmd/tests.sh](tools/mtmd/tests.sh)
- [tools/mtmd/tests/test-deepseek-ocr.py](tools/mtmd/tests/test-deepseek-ocr.py)

</details>



## Purpose and Scope

`libmtmd` is the multimodal library in `llama.cpp`. Its public API connects a text model to media inputs represented as images or audio, while the internal implementation loads projector models from `.mmproj` files, preprocesses media, and produces embeddings for use with llama inference. This page covers the library architecture, image and audio data paths, projector implementations, and the `mtmd-cli` tool. The public API is experimental and subject to breaking changes [tools/mtmd/mtmd.h:19-34]().

Sources: [tools/mtmd/mtmd.h:19-34]()

## Overview and Architecture

`libmtmd` bridges media inputs and a text model. The public API exposes opaque types such as `mtmd_context`, `mtmd_bitmap`, `mtmd_input_chunk`, and `mtmd_input_chunks`, distinguishing text, image, and audio chunks. An `mtmd_context` is initialized with an `.mmproj` path and a `llama_model`; its parameters include backend selection, threading, image-token limits, batching, warmup, and progress callbacks [tools/mtmd/mtmd.h:54-68](), [tools/mtmd/mtmd.h:100-138]().

The implementation is split across public API code, media preprocessing, and projector loading/execution. The `mtmd` target includes `mtmd.cpp`, `mtmd-model.cpp`, `mtmd-subcontext.cpp`, image and audio processors, and model-specific graph implementations [tools/mtmd/CMakeLists.txt:15-32](), [tools/mtmd/mtmd-model.cpp:32-115](), [tools/mtmd/mtmd-subcontext.cpp]().

### Core Data Flow

The diagram below bridges natural language concepts of raw media to code entities used in the implementation [tools/mtmd/mtmd.h:162-184](), [tools/mtmd/mtmd-model.cpp:117-163](), [tools/mtmd/mtmd-helper.cpp:111-193]().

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

Sources: [tools/mtmd/mtmd.h:162-184](), [tools/mtmd/mtmd-model.cpp:117-163](), [tools/mtmd/mtmd-helper.cpp:111-193]()

## Supported Models and Modalities

The build includes model-specific implementations for vision, audio, and audio-generation paths. Implementations include `llava.cpp`, `granite-speech.cpp`, `mimovl.cpp`, and `qwen2vl.cpp`. These implementations construct GGML computation graphs for modality encoders [tools/mtmd/CMakeLists.txt:38-113](), [tools/mtmd/models/models.h:16-103]().

Internally, `mtmd_modality` distinguishes vision, audio, and generated audio. Hyperparameters (`mtmd_hparams`) carry modality-specific settings, including image resize/patch settings, audio mel bins, and projector types [tools/mtmd/mtmd-model.cpp:117-180]().

| Area | Code entities | Role |
|---|---|---|
| Vision graphs | `mtmd_graph_siglip`, `mtmd_graph_gemma4v`, `mtmd_graph_pixtral`, `mtmd_graph_qwen2vl`, `mtmd_graph_mimovl` | Model-specific graph classes building vision towers [tools/mtmd/models/models.h:16-103](). |
| Audio graphs | `mtmd_graph_nemotron_transcribe`, `mtmd_graph_granite_speech` | Audio graph implementations supporting sequence encoding, transcription, and convolutions [tools/mtmd/models/models.h:33-47]() |
| Projector configuration | `mtmd_hparams`, `mtmd_proj_type` | Stores projection dimensions, layer norms, and projector variants [tools/mtmd/mtmd-model.cpp:133-180](). |

Sources: [tools/mtmd/CMakeLists.txt:38-113](), [tools/mtmd/models/models.h:16-103](), [tools/mtmd/mtmd-model.cpp:117-180]()

## Implementation Details

### Public API and Initialization

The public API in `mtmd.h` is C-compatible and uses opaque context, bitmap, chunk, and batch types. `mtmd_context_params` controls options including GPU use, device, thread count, flash attention, warmup, image token bounds, batch token limits, and progress reporting [tools/mtmd/mtmd.h:108-136]().

`mtmd_init_from_file()` accepts the `.mmproj` filename, the associated `llama_model`, and context parameters, returning an `mtmd_context` or `nullptr` on failure [tools/mtmd/mtmd.h:144-146]().

The internal `mtmd_model_loader` parses GGUF metadata such as `KEY_PROJ_TYPE`, `KEY_HAS_VISION_ENC`, and `KEY_HAS_AUDIO_ENC`, validating tensor sizes and dimensions before building execution backends in `mtmd_subcontext` [tools/mtmd/mtmd-model.cpp:32-115]().

Sources: [tools/mtmd/mtmd.h:108-146](), [tools/mtmd/mtmd-model.cpp:32-115]()

### Projector Execution and GGML Graphs

Projectors map encoder hidden states into the text model's embedding space. For instance, `mtmd_graph_gemma4v` and `mtmd_graph_mimovl` build vision transformer graphs with patch embeddings, position embeddings, self-attention layers, and MLP projection layers [tools/mtmd/models/models.h:21-26](), [tools/mtmd/models/models.h:95-102]().

Specialized models like `mtmd_graph_minimax_m3` implement custom RoPE applications and sequence merging [tools/mtmd/models/models.h:89-93](). Audio preprocessors such as `mtmd_audio_preprocessor_whisper` compute log-mel spectrograms using custom FFT and filterbank routines [tools/mtmd/mtmd-audio.h:13-53](), [tools/mtmd/mtmd-audio.h:121-129]().

Sources: [tools/mtmd/models/models.h:21-102](), [tools/mtmd/mtmd-audio.h:13-129]()

### Media Bitmaps and Serialization

An image `mtmd_bitmap` stores RGB bytes with dimensions `nx` and `ny`. An audio bitmap stores PCM F32 samples, with `nx` representing sample count and `ny` set to one [tools/mtmd/mtmd.cpp:198-204]().

The `mtmd_serialization` struct writes version numbers and typed values into byte vectors with bounds checking. Versioning rules enforce compatibility across schema updates (`MTMD_SERIALIZATION_VERSION = 5`) [tools/mtmd/mtmd.cpp:52-100](). Image serialization stores metadata but intentionally leaves pixel buffers as placeholders [tools/mtmd/mtmd.cpp:128-167]().

Sources: [tools/mtmd/mtmd.cpp:52-167](), [tools/mtmd/mtmd.cpp:198-204]()

### Subcontext Execution and Backends

`mtmd_backends` initializes CPU and GPU backends using backend device APIs and creates schedulers to schedule tensor evaluation across devices [tools/mtmd/mtmd-subcontext.cpp](). `mtmd_subcontext` handles dummy batch warmup, memory compute sizing, and dispatching graph evaluation [tools/mtmd/mtmd-subcontext.cpp]().

Sources: [tools/mtmd/mtmd-subcontext.cpp]()

## Image Preprocessing and Utilities

Image preprocessing transforms raw image bitmaps into floating-point tensors normalized according to means and standard deviations [tools/mtmd/mtmd-image.cpp:7-34](). Preprocessors handle fixed-size, dynamic-size (`mtmd_image_preprocessor_dyn_size`), and tiled UHD inputs (`mtmd_image_preprocessor_llava_uhd`) [tools/mtmd/mtmd-image.h:65-144]().

| Preprocessing concern | Relevant entities | Notes |
|---|---|---|
| Image dimensions & Slices | `mtmd_image_preprocessor_llava_uhd`, `slice_instructions`, `calc_size_preserved_ratio` | Handles overview image and tile slicing logic [tools/mtmd/mtmd-image.cpp:123-157](), [tools/mtmd/mtmd-image.h:65-89](). |
| Dynamic Resize | `mtmd_image_preprocessor_dyn_size` | Resizes images to multiples of patch size and merge factor while preserving aspect ratio [tools/mtmd/mtmd-image.h:138-144](). |

Sources: [tools/mtmd/mtmd-image.cpp:7-157](), [tools/mtmd/mtmd-image.h:65-144]()

## Audio Paths and Preprocessing

Audio processing handles raw PCM waveforms or mel filterbank bins. `mtmd_audio_cache` builds sin/cos tables, Hann windows, and mel filterbank matrices dynamically [tools/mtmd/mtmd-audio.cpp:17-130](). Implementations like `mtmd_audio_preprocessor_whisper` and `mtmd_audio_preprocessor_muse_spark_audio` handle feature extraction and chunking [tools/mtmd/mtmd-audio.h:121-135]().

Sources: [tools/mtmd/mtmd-audio.cpp:17-130](), [tools/mtmd/mtmd-audio.h:121-135]()

## The mtmd-cli Tool

`mtmd-cli.cpp` provides an experimental command-line playground for multimodal inference (`llama-llava-cli`, `llama-minicpmv-cli`, etc.) [tools/mtmd/CMakeLists.txt:198-218](), [tools/mtmd/mtmd-cli.cpp:34-50](). It initializes `mtmd_cli_context`, sets up sampling and chat templates (`common_chat_templates_init`), loads images or audio files via `mtmd_helper_bitmap_init_from_file`, and drives interactive chat loops or single-prompt inference [tools/mtmd/mtmd-cli.cpp:76-180]().

Sources: [tools/mtmd/CMakeLists.txt:198-218](), [tools/mtmd/mtmd-cli.cpp:34-180]()

## Summary Diagram: User Scenario to Code Entities

**Diagram: User scenario mapping to implementation classes and functions**

```mermaid
graph TD
    cliInput["llama-llava-cli / mtmd-cli.cpp"] --> initFile["mtmd_init_from_file"]
    initFile --> modelLoader["mtmd_model_loader"]
    modelLoader --> subCtx["mtmd_subcontext"]
    subCtx --> backends["ggml_backend_sched"]
    subCtx --> graphBuild["mtmd_graph::build"]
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

Sources: [tools/mtmd/mtmd-model.cpp:32-115](), [tools/mtmd/mtmd-helper.cpp:111-193](), [tools/mtmd/mtmd-cli.cpp:76-180]()

---

# Page: Text-to-Speech (TTS)

# Text-to-Speech (TTS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test-mtmd-impl.cpp](tests/test-mtmd-impl.cpp)
- [tools/mtmd/mtmd-audio.cpp](tools/mtmd/mtmd-audio.cpp)
- [tools/mtmd/mtmd-audio.h](tools/mtmd/mtmd-audio.h)
- [tools/mtmd/mtmd-image.cpp](tools/mtmd/mtmd-image.cpp)
- [tools/mtmd/mtmd-image.h](tools/mtmd/mtmd-image.h)
- [tools/tts/README.md](tools/tts/README.md)
- [tools/tts/tts.cpp](tools/tts/tts.cpp)

</details>



## Purpose and Scope

This page describes the Text-to-Speech (TTS) and audio generation infrastructure in `llama.cpp`, centered around the `llama-tts` playground binary (`tools/tts/tts.cpp`), the `libmtmd` multimedia library audio preprocessors and helpers (`tools/mtmd/mtmd-audio.h`, `tools/mtmd/mtmd-audio.cpp`), the Qwen3-TTS speaker encoder, WavTokenizer audio decoding pipelines, and the domain-specific text normalization pattern matching system (`common/chat-tts-norm.h`) [tools/tts/tts.cpp:14-18](), [tools/mtmd/mtmd-audio.h:1-119](), [common/chat-tts-norm.h:1-62]().

Sources: [tools/tts/tts.cpp:14-18](), [tools/mtmd/mtmd-audio.h:1-119](), [common/chat-tts-norm.h:1-62]()

---

## The `llama-tts` CLI Tool (`tools/tts/tts.cpp`)

The `llama-tts` executable serves as a playground binary for testing speech synthesis capabilities across multi-modal LLM backbones [tools/tts/tts.cpp:14-18]().

### Execution Flow and Initialization

1. **Parameter Parsing**: `common_params_parse` handles command-line arguments using `LLAMA_EXAMPLE_TTS` [tools/tts/tts.cpp:46-53]().
2. **Embedding Activation**: Forces `params.embedding = true` to pass hidden states directly to audio generation helpers [tools/tts/tts.cpp:69-70]().
3. **Model & Context Loading**: Initializes the backbone LLM via `common_init_from_params` and loads the multimodal projector context (`mctx`) using `mtmd_init_from_file` [tools/tts/tts.cpp:79-95]().
4. **Speaker & Voice Handling**: Resolves speaker reference files (`--tts-speaker-file`) or predefined model voices (`--tts-voice`) into speaker bitmaps [tools/tts/tts.cpp:105-134]().
5. **Prompt Formatting**: Integrates with chat templates (`common_chat_get_tts_prompt`) to format language- and voice-aware prompts [tools/tts/tts.cpp:136-151]().

Sources: [tools/tts/tts.cpp:46-175]()

---

## Audio Processing and Preprocessing Pipeline (`mtmd-audio`)

Audio decoding and feature extraction in `libmtmd` rely on specialized preprocessors defined in `tools/mtmd/mtmd-audio.h` and implemented in `tools/mtmd/mtmd-audio.cpp` [tools/mtmd/mtmd-audio.h:83-119]() [tools/mtmd/mtmd-audio.cpp:1-122]().

### Key Audio Utilities and Cache Structures

- **`mtmd_audio_cache`**: Manages precomputed sinusoidal values, Hann windows, and mel filterbank matrices [tools/mtmd/mtmd-audio.h:30-53]().
- **`mtmd_audio_mel_config`**: Configuration structure containing sample rates, hop lengths, FFT bins, and backend scheduler bindings [tools/mtmd/mtmd-audio.h:63-82]().
- **`mtmd_audio_preprocessor`**: Abstract base class managing audio chunking, mel-spectrogram conversion, and raw waveform processing [tools/mtmd/mtmd-audio.h:93-119](). Specialized implementations include:
  - `mtmd_audio_preprocessor_whisper`: Whisper-style log-mel feature extraction [tools/mtmd/mtmd-audio.h:121-129]().
  - `mtmd_audio_preprocessor_muse_spark_audio`: Raw waveform preprocessing for Spark-Audio/Fish S2 style models [tools/mtmd/mtmd-audio.h:131-135]().
  - `mtmd_audio_preprocessor_spk_ref`: Speaker reference truncation [tools/mtmd/mtmd-audio.h:137-144]().
  - `mtmd_audio_preprocessor_vibevoice_asr`: VibeVoice RMS normalization and causal context chunking [tools/mtmd/mtmd-audio.h:146-155]().

Sources: [tools/mtmd/mtmd-audio.h:30-155](), [tools/mtmd/mtmd-audio.cpp:1-130]()

---

## Text Normalization Pipeline (`chat-tts-norm`)

Text-to-speech models require rigorous text normalization before tokenization (spelling out numbers, currencies, dates, punctuation mapping, and spacing fixes). Because Jinja engines lack standard regex engines and platform `std::regex` or Python `re` implementations diverge, `llama.cpp` implements a fully specified, lightweight pattern matching and replacement language (`common_tts_norm_pattern`) in `common/chat-tts-norm.h` [common/chat-tts-norm.h:9-62]().

### Core Classes and Functions

- **`common_tts_norm_pattern`**: Compiled representation of a normalization pattern rule [common/chat-tts-norm.h:24-42]().
- **`common_tts_norm_segment`**: Struct representing matched or unmatched text segments with capture group byte offsets [common/chat-tts-norm.h:44-50]().
- **`common_tts_norm_scan()`**: Scans input text and splits it into matched and unmatched segments using ordered alternation and non-empty matching semantics [common/chat-tts-norm.h:52-54]().
- **`common_tts_norm_sub()`**: Replaces non-overlapping pattern matches using reference groups (`%0`, `%1`..`%9`) [common/chat-tts-norm.h:56-58]().
- **`common_chat_tts_norm_add_builtins()`**: Injects `tts_norm_scan` and `tts_norm_sub` into task template contexts [common/chat-tts-norm.h:60-62]().

Sources: [common/chat-tts-norm.h:1-62]()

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
        AudioPreproc["mtmd_audio_preprocessor"]
    end

    UserPrompt --> Params
    SpeakerFile --> Mmproj
    VoiceName --> Mmproj
    LangCode --> ChatTpl
    Params --> ChatTpl
    ChatTpl --> GenAudio
    Mmproj --> GenAudio
    GenAudio --> Pipeline
    Pipeline --> AudioPreproc
```

Sources: [tools/tts/tts.cpp:46-150](), [tools/mtmd/mtmd-audio.h:93-119]()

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

Sources: [common/chat-tts-norm.h:1-62]()

---

## Supported Model Architectures and Usage

`llama-tts` supports several distinct speech synthesis architectures through `mmproj` GGUF files and backbone weights [tools/tts/README.md:1-25]().

| Model Architecture | Key Parameters | Conversion / Usage Notes |
|---|---|---|
| **Qwen3-TTS** | `--tts-lang`, `--tts-speaker-file` | Uses speaker encoder subgraph and mel-spectrogram feature extractors [tools/tts/README.md:12-19](), [tools/mtmd/mtmd-audio.h:121-129](). |
| **Pocket TTS** | `--tts-speaker-file`, `--tts-voice` | Supports voice cloning or predefined voices from `embeddings/*.safetensors` [tools/tts/README.md:17-21](). |
| **Soprano** | `--temp 0` | Fixed voice; requires normalized English text; `lang` parameter unused [tools/tts/README.md:17-21](). |
| **LFM3-Audio** | `--tts-voice` (`male`/`female`), `--tts-lang` | Uses depthformer and codec decoder embedded in `mmproj` [tools/tts/README.md:17-21](). |
| **Chatterbox** | `--tts-lang`, `--tts-speaker-file`, `--tts-voice` | Supports Turbo (English) and Multilingual V3 variants with classifier-free guidance [tools/tts/README.md:17-21](). |

Sources: [tools/tts/README.md:1-25](), [tools/mtmd/mtmd-audio.h:121-129]()

---

# Page: Built-in Tools and MCP Integration

# Built-ين Tools and MCP Integration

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

</details>



## Purpose and Scope
This document details the architecture and implementation of built-in tools, execution isolation layers (`tools_io`), and Model Context Protocol (MCP) server integration within `llama-server` (`tools/server/`) [tools/server/README-dev.md:1-111](). For security reasons, features that execute external shell commands or perform file I/O must be explicitly enabled and remain disabled by default [tools/server/README-dev.md:24]().

---

## 1. The `/tools` HTTP API Architecture

The HTTP interface exposes a unified tool registry via the `server_tools` structure [tools/server/server-tools.h:37-56](). The API provides two primary endpoints handled by `server_tools::handle_get` and `server_tools::handle_post`:
- `GET /tools`: Returns JSON definitions of all available built-in and MCP-discovered tools.
- `POST /tools`: Executes a specific tool invocation, accepting tool name, arguments, and optional context headers like working directory (`x-tool-cwd`) [tools/server/server-tools.cpp:136-147]() or container runtime isolation (`x-tool-runtime`) [tools/server/server-tools.cpp:188-193]().

```mermaid
graph TD
    Client["HTTP Client"] -->|"GET/POST /tools"| HttpContext["server_http_context (tools/server/server-http.h)"]
    HttpContext -->|"route request"| ServerTools["server_tools (tools/server/server-tools.h)"]
    ServerTools -->|"handle_get"| HandleGet["server_tools::handle_get (tools/server/server-tools.cpp)"]
    ServerTools -->|"handle_post"| HandlePost["server_tools::handle_post (tools/server/server-tools.cpp)"]
    HandlePost -->|"invoke"| ToolInvoke["server_tool::invoke (tools/server/server-tools.h)"]
    ToolInvoke -->|"delegates file/shell"| ToolsIO["tools_io (tools/server/server-tools.cpp)"]
    ToolInvoke -->|"delegates MCP RPC"| ServerMCP["server_mcp (tools/server/server-mcp.h)"]
```
Sources: [tools/server/server-tools.h:37-56](), [tools/server/server-tools.cpp:133-193]()

---

## 2. Built-in Filesystem and Shell Tools

Built-in server tools derive from the `server_tool` abstract base class [tools/server/server-tools.h:12-33](). Each tool defines metadata such as its name, display name, write permission requirements (`permission_write`), streaming support (`support_stream`), and working-directory awareness (`uses_cwd`).

Key operations include:
- **Filesystem Tools**: `read_file`, `write_file`, `edit_file` (with strict unique-match checks for old text blocks) [tools/server/tests/unit/test_tools_builtin.py:56-112](), and `grep_search` [tools/server/tests/unit/test_tools_builtin.py:41-54]().
- **Shell Tool**: `exec_shell_command` executes command-line processes and supports streaming output chunks via Server-Sent Events (SSE) [tools/server/tests/unit/test_tools_builtin.py:114-130]().

```mermaid
graph TD
    Base["server_tool (tools/server/server-tools.h)"] --> ReadFile["read_file"]
    Base --> WriteFile["write_file"]
    Base --> EditFile["edit_file"]
    Base --> GrepSearch["grep_search"]
    Base --> ShellExec["exec_shell_command"]
    ShellExec -->|"stream=true"| SSEStream["Server-Sent Events Stream"]
```
Sources: [tools/server/server-tools.h:12-33](), [tools/server/tests/unit/test_tools_builtin.py:41-130]()

---

## 3. Execution Isolation via `tools_io`

To securely sandbox filesystem and shell operations, `llama-server` implements the `tools_io` virtual interface [tools/server/server-tools.cpp:148-184](). 

The `tools_io` interface abstracts path resolution, directory walking (`list_entries`), file querying, and subprocess execution (`run`) [tools/server/server-tools.cpp:158-183](). Depending on server configuration and incoming request headers (`x-tool-cwd` and `x-tool-runtime`), the engine binds to different execution runtimes:
- **Local Runtime**: Direct system calls bounded by process permissions and target directories.
- **Container Runtime**: Executes commands and resolves paths inside ephemeral or persistent container engines (e.g., Docker or Podman) specified via headers [tools/server/tests/unit/test_tools_builtin.py:163-192]().

```mermaid
graph TD
    Req["HTTP Request"] -->|"x-tool-cwd / x-tool-runtime headers"| ToolsIO["tools_io virtual interface (tools/server/server-tools.cpp)"]
    ToolsIO -->|"Local implementation"| LocalExec["Host OS Filesystem & Subprocesses"]
    ToolsIO -->|"Container implementation"| ContainerExec["Docker / Podman Container Engine"]
    ToolsIO -->|"SSH implementation"| SSHExec["Remote SSH Target"]
```
Sources: [tools/server/server-tools.cpp:148-184](), [tools/server/tests/unit/test_tools_builtin.py:132-193]()

---

## 4. Model Context Protocol (MCP) Integration

The MCP integration enables `llama-server` to connect to external Model Context Protocol servers using Cursor-compatible `mcpServers` JSON configurations [tools/server/server-mcp.h:16-30]().

### Core Components
- `server_mcp_server_config`: Parses JSON configurations containing command paths, arguments, environment variables, working directories, and timeout parameters [tools/server/server-mcp.h:19-30]().
- `server_mcp_transport`: Abstract base class managing JSON-RPC 2.0 session handshakes, request ID correlation, and error recovery [tools/server/server-mcp.h:50-89]().
- `server_mcp_stdio`: Concrete transport implementation spawning child processes over standard input/output using newline-delimited JSON (NDJSON) framing [tools/server/server-mcp.h:95-127]().
- `server_mcp`: Manager class responsible for lazy server (re)spawning, dead-server cooldown tracking, and unified tool registry maintenance [tools/server/server-mcp.h:133-177]().

### Transport Pumping and Framing
Child process stdout is asynchronously read and parsed into NDJSON lines using non-blocking polling (`poll()` on POSIX or `PeekNamedPipe()` on Windows) to prevent deadlocks during server shutdown or stream stalls [tools/server/server-mcp.cpp:27-130](). Tools exposed by MCP servers are registered under a compound naming scheme (`<server>_<tool>`) [tools/server/tests/unit/test_mcp_servers.py:48-76]().

```mermaid
graph TD
    ServerMcp["server_mcp manager (tools/server/server-mcp.h)"] -->|"spawns"| StdioTransport["server_mcp_stdio (tools/server/server-mcp.h)"]
    StdioTransport -->|"writer thread"| StdinPipe["server_pipe to_server (tools/server/server-mcp.h)"]
    ChildProc["External MCP Server Process"] -->|"stdout NDJSON"| ReaderThread["mcp_pump_ndjson (tools/server/server-mcp.cpp)"]
    ReaderThread -->|"from_server queue"| TransportBase["server_mcp_transport (tools/server/server-mcp.h)"]
    TransportBase -->|"correlate id & result"| CallTool["server_mcp::call_tool (tools/server/server-mcp.cpp)"]
```
Sources: [tools/server/server-mcp.h:19-177](), [tools/server/server-mcp.cpp:27-130]()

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
Sources: [tools/ui/src/lib/stores/tools.svelte.ts:41-113]()

---

# Page: Model Pipeline

# Model Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conversion/__init__.py](conversion/__init__.py)
- [conversion/base.py](conversion/base.py)
- [convert_hf_to_gguf.py](convert_hf_to_gguf.py)
- [convert_hf_to_gguf_update.py](convert_hf_to_gguf_update.py)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [gguf-py/gguf/gguf_writer.py](gguf-py/gguf/gguf_writer.py)
- [gguf-py/gguf/tensor_mapping.py](gguf-py/gguf/tensor_mapping.py)
- [src/llama-arch.cpp](src/llama-arch.cpp)
- [src/llama-arch.h](src/llama-arch.h)
- [src/llama-hparams.cpp](src/llama-hparams.cpp)
- [src/llama-hparams.h](src/llama-hparams.h)
- [src/llama-model-saver.cpp](src/llama-model-saver.cpp)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/llama-vocab.cpp](src/llama-vocab.cpp)
- [src/llama-vocab.h](src/llama-vocab.h)
- [src/models/models.h](src/models/models.h)
- [tests/fusion/MTL.csv](tests/fusion/MTL.csv)
- [tests/test-llama-archs.cpp](tests/test-llama-archs.cpp)

</details>



## Purpose and Scope

This page outlines the model lifecycle in `llama.cpp`: obtaining model files, converting supported HuggingFace models to GGUF via `convert_hf_to_gguf.py` [convert_hf_to_gguf.py:1-50]() and `conversion/base.py`, optionally preparing lower-precision output [convert_hf_to_gguf.py:60-62](), and loading the resulting model in the runtime (`src/llama-model.h`) [src/llama-model.h:1-21](). It is a parent-page overview; for complete implementation details, see [GGUF File Format](#7.1), [Model Conversion from HuggingFace](#7.2), [Quantization Techniques](#7.3), and [Model Acquisition and Management](#7.4).

Sources: [convert_hf_to_gguf.py:1-62](), [src/llama-model.h:1-21]()

---

## Pipeline Overview

A typical path starts with a local model directory or a HuggingFace repository identifier [convert_hf_to_gguf.py:68-71](). The conversion pipeline utilizes `ModelBase` subclasses in `conversion/base.py` to parse hyperparameters and map tensors (`TensorNameMap`) before writing out standardized GGUF structures via `GGUFWriter` [gguf-py/gguf/gguf_writer.py:67-116](). GGUF output is then available for runtime loading [src/llama-model.h:18-21](), with quantization as an optional preparation step. For details, see [Model Acquisition and Management](#7.4), [Model Conversion from HuggingFace](#7.2), and [Quantization Techniques](#7.3).

Title: "ModelLifecycleDataflow"
```mermaid
flowchart LR
    A["ModelSource"] --> B["convert_hf_to_gguf.py"]
    B --> C["ModelBase"]
    C --> D["TensorNameMap"]
    D --> E["GGUFWriter"]
    E --> F["QuantizationStage"]
    E --> G["RuntimeLoading"]
    F --> G
    G --> H["llama_model"]
```

Sources: [convert_hf_to_gguf.py:48-71](), [gguf-py/gguf/gguf_writer.py:67-116](), [src/llama-model.h:18-21]()

Title: "ConversionAndRuntimeCodeDispatch"
```mermaid
flowchart TB
    HF["HuggingFaceModel"] --> DETECT["get_model_architecture"]
    DETECT --> CLASS["get_model_class"]
    CLASS --> BASE["ModelBase"]
    BASE --> MAP["TensorNameMap"]
    MAP --> WRITER["GGUFWriter"]
    WRITER --> META["GGUFWriterState"]
    META --> ARCH["general.architecture"]
    ARCH --> ENUM["llm_type"]
    ENUM --> DISPATCH["llama_model_mapping"]
    DISPATCH --> IMPL["llama_model_llama"]
```

Sources: [convert_hf_to_gguf.py:18-27](), [src/llama-model.cpp:43-52](), [src/llama-model.h:23-26]()

---

## Acquisition and Conversion

The conversion scripts accept a model directory or a remote HuggingFace repository name [convert_hf_to_gguf.py:68-71](). Options include output type (`--outtype`) [convert_hf_to_gguf.py:60-62](), split limits, and specialized exports [convert_hf_to_gguf.py:89-123](). The conversion module hierarchy [conversion/base.py] provides architecture selection and model classes (`ModelBase`), while tensor-name mappings (`TensorNameMap`) connect source framework names to standardized model tensor categories [gguf-py/gguf/tensor_mapping.py:8-39](). For details, see [Model Acquisition and Management](#7.4) and [Model Conversion from HuggingFace](#7.2).

| Pipeline concern | Code entity | Role |
|---|---|---|
| Input model | `parse_args` [convert_hf_to_gguf.py:48-71]() | Accepts a local directory or repository path. |
| Remote input | `--remote` flag [convert_hf_to_gguf.py:113-116]() | Enables remote safetensors/config loading. |
| Architecture conversion | `ModelBase` [conversion/base.py] | Base class for model conversion logic. |
| Tensor mapping | `TensorNameMap` [gguf-py/gguf/tensor_mapping.py:8-9]() | Holds source-name mappings for model tensors. |
| Output | `GGUFWriter` [gguf-py/gguf/gguf_writer.py:67-116]() | Manages GGUF metadata, tensors, and shards. |

Sources: [convert_hf_to_gguf.py:48-116](), [gguf-py/gguf/tensor_mapping.py:8-39](), [gguf-py/gguf/gguf_writer.py:67-116]()

---

## GGUF Output and Runtime Loading

GGUF provides a shared handoff between conversion and runtime loading [src/llama-model.h:18-21](). The format encodes binary structures (`GGUF_MAGIC`, `GGUF_VERSION`), metadata key-values (`Keys::General` [gguf-py/gguf/constants.py:21-28]()), and tensor storage with strict alignment rules (`GGUF_DEFAULT_ALIGNMENT` [gguf-py/gguf/constants.py:10-15]()). In the runtime, model definitions (`llm_type` [src/llama-model.h:23-163](), `llama_layer_posnet` [src/llama-model.h:172-205](), etc.) deserialize these structures into execution-ready memory layouts. For details, see [GGUF File Format](#7.1).

Sources: [gguf-py/gguf/constants.py:10-28](), [src/llama-model.h:18-205]()

---

## Quantization

Conversion supports various output tensor types and precisions (e.g., `--outtype f32, f16, bf16, q8_0`) [convert_hf_to_gguf.py:60-62](), which can be further optimized via quantization tools (`llama-quantize`). Quantization reduces memory bandwidth requirements and model footprint, balancing performance and accuracy tradeoffs. Quantization workflows, imatrix generation, and quality metrics are covered in [Quantization Techniques](#7.3).

Sources: [convert_hf_to_gguf.py:60-62]()

---

## Architecture and Tokenizer Compatibility

The runtime associates GGUF architecture headers (`llm_arch` [src/llama-arch.h:13-195]()) with internal model structures [src/llama-model.h:23-163](). Tokenization, vocabulary handling (`llama_vocab` [src/llama-vocab.cpp:1-65]()), and attention configurations ensure proper context orchestration during inference. For details on architecture conversion, see [Model Conversion from HuggingFace](#7.2); for GGUF metadata and vocabulary details, see [GGUF File Format](#7.1).

Sources: [src/llama-arch.h:13-195](), [src/llama-vocab.cpp:1-65](), [src/llama-model.h:23-163]()

---

## Child Pages

- [GGUF File Format](#7.1) — Binary structure, metadata key-values, tensor storage, alignment, endianness, and `gguf-py` scripts.
- [Model Conversion from HuggingFace](#7.2) — Converter architecture (`ModelBase`), tensor mapping modules, and conversion pipelines.
- [Quantization Techniques](#7.3) — Quantization methods, `llama-quantize`, imatrix generation, and quality/performance tradeoffs.
- [Model Acquisition and Management](#7.4) — HuggingFace downloads, ModelScope integration, GGUF split files, and caching.

Sources: [convert_hf_to_gguf.py:1-50](), [src/llama-model.h:1-21]()

---

# Page: GGUF File Format

# GGUF File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [examples/convert-llama2c-to-ggml/convert-llama2c-to-ggml.cpp](examples/convert-llama2c-to-ggml/convert-llama2c-to-ggml.cpp)
- [ggml/include/gguf.h](ggml/include/gguf.h)
- [ggml/src/gguf.cpp](ggml/src/gguf.cpp)
- [gguf-py/README.md](gguf-py/README.md)
- [gguf-py/examples/reader.py](gguf-py/examples/reader.py)
- [gguf-py/gguf/gguf_reader.py](gguf-py/gguf/gguf_reader.py)
- [gguf-py/gguf/scripts/gguf_convert_endian.py](gguf-py/gguf/scripts/gguf_convert_endian.py)
- [gguf-py/gguf/scripts/gguf_dump.py](gguf-py/gguf/scripts/gguf_dump.py)
- [gguf-py/gguf/scripts/gguf_editor_gui.py](gguf-py/gguf/scripts/gguf_editor_gui.py)
- [gguf-py/gguf/scripts/gguf_hash.py](gguf-py/gguf/scripts/gguf_hash.py)
- [gguf-py/gguf/scripts/gguf_new_metadata.py](gguf-py/gguf/scripts/gguf_new_metadata.py)
- [gguf-py/gguf/scripts/gguf_set_metadata.py](gguf-py/gguf/scripts/gguf_set_metadata.py)
- [gguf-py/pyproject.toml](gguf-py/pyproject.toml)
- [gguf-py/tests/test_gguf_reader_validation.py](gguf-py/tests/test_gguf_reader_validation.py)
- [pyproject.toml](pyproject.toml)
- [requirements/requirements-compare-llama-bench.txt](requirements/requirements-compare-llama-bench.txt)
- [requirements/requirements-convert_legacy_llama.txt](requirements/requirements-convert_legacy_llama.txt)
- [requirements/requirements-gguf_editor_gui.txt](requirements/requirements-gguf_editor_gui.txt)
- [requirements/requirements-server-bench.txt](requirements/requirements-server-bench.txt)
- [requirements/requirements-test-tokenizer-random.txt](requirements/requirements-test-tokenizer-random.txt)
- [requirements/requirements-tool_bench.txt](requirements/requirements-tool_bench.txt)
- [tests/test-gguf.cpp](tests/test-gguf.cpp)
- [tools/server/tests/requirements.txt](tools/server/tests/requirements.txt)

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

- [conversion/__init__.py](conversion/__init__.py)
- [conversion/bailingmoe.py](conversion/bailingmoe.py)
- [conversion/base.py](conversion/base.py)
- [conversion/chatglm.py](conversion/chatglm.py)
- [conversion/deci.py](conversion/deci.py)
- [conversion/exaone.py](conversion/exaone.py)
- [conversion/gemma.py](conversion/gemma.py)
- [conversion/glm.py](conversion/glm.py)
- [conversion/kimi_k3.py](conversion/kimi_k3.py)
- [conversion/llama.py](conversion/llama.py)
- [conversion/mimo.py](conversion/mimo.py)
- [conversion/minicpm.py](conversion/minicpm.py)
- [conversion/nemotron.py](conversion/nemotron.py)
- [convert_hf_to_gguf.py](convert_hf_to_gguf.py)
- [convert_hf_to_gguf_update.py](convert_hf_to_gguf_update.py)
- [examples/model-conversion/Makefile](examples/model-conversion/Makefile)
- [examples/model-conversion/README.md](examples/model-conversion/README.md)
- [examples/model-conversion/requirements.txt](examples/model-conversion/requirements.txt)
- [examples/model-conversion/scripts/causal/compare-embeddings-logits.sh](examples/model-conversion/scripts/causal/compare-embeddings-logits.sh)
- [examples/model-conversion/scripts/causal/compare-logits.py](examples/model-conversion/scripts/causal/compare-logits.py)
- [examples/model-conversion/scripts/causal/convert-model.sh](examples/model-conversion/scripts/causal/convert-model.sh)
- [examples/model-conversion/scripts/causal/run-casual-gen-embeddings-org.py](examples/model-conversion/scripts/causal/run-casual-gen-embeddings-org.py)
- [examples/model-conversion/scripts/causal/run-converted-model-embeddings-logits.sh](examples/model-conversion/scripts/causal/run-converted-model-embeddings-logits.sh)
- [examples/model-conversion/scripts/causal/run-converted-model.sh](examples/model-conversion/scripts/causal/run-converted-model.sh)
- [examples/model-conversion/scripts/causal/run-org-model.py](examples/model-conversion/scripts/causal/run-org-model.py)
- [examples/model-conversion/scripts/embedding/compare-embeddings-logits.sh](examples/model-conversion/scripts/embedding/compare-embeddings-logits.sh)
- [examples/model-conversion/scripts/embedding/convert-model.sh](examples/model-conversion/scripts/embedding/convert-model.sh)
- [examples/model-conversion/scripts/embedding/run-converted-model.sh](examples/model-conversion/scripts/embedding/run-converted-model.sh)
- [examples/model-conversion/scripts/embedding/run-original-model.py](examples/model-conversion/scripts/embedding/run-original-model.py)
- [examples/model-conversion/scripts/utils/__init__.py](examples/model-conversion/scripts/utils/__init__.py)
- [examples/model-conversion/scripts/utils/check-nmse.py](examples/model-conversion/scripts/utils/check-nmse.py)
- [examples/model-conversion/scripts/utils/common.py](examples/model-conversion/scripts/utils/common.py)
- [examples/model-conversion/scripts/utils/compare_tokens.py](examples/model-conversion/scripts/utils/compare_tokens.py)
- [examples/model-conversion/scripts/utils/create-collection-add-model.sh](examples/model-conversion/scripts/utils/create-collection-add-model.sh)
- [examples/model-conversion/scripts/utils/inspect-converted-model.sh](examples/model-conversion/scripts/utils/inspect-converted-model.sh)
- [examples/model-conversion/scripts/utils/inspect-org-model.py](examples/model-conversion/scripts/utils/inspect-org-model.py)
- [examples/model-conversion/scripts/utils/semantic_check.py](examples/model-conversion/scripts/utils/semantic_check.py)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [gguf-py/gguf/gguf_writer.py](gguf-py/gguf/gguf_writer.py)
- [gguf-py/gguf/tensor_mapping.py](gguf-py/gguf/tensor_mapping.py)
- [gguf-py/gguf/vocab.py](gguf-py/gguf/vocab.py)
- [pyrightconfig.json](pyrightconfig.json)
- [requirements.txt](requirements.txt)
- [requirements/requirements-convert_hf_to_gguf.txt](requirements/requirements-convert_hf_to_gguf.txt)
- [requirements/requirements-convert_hf_to_gguf_update.txt](requirements/requirements-convert_hf_to_gguf_update.txt)
- [requirements/requirements-convert_llama_ggml_to_gguf.txt](requirements/requirements-convert_llama_ggml_to_gguf.txt)
- [requirements/requirements-convert_lora_to_gguf.txt](requirements/requirements-convert_lora_to_gguf.txt)
- [scripts/check-requirements.sh](scripts/check-requirements.sh)
- [src/llama-arch.cpp](src/llama-arch.cpp)
- [src/llama-arch.h](src/llama-arch.h)
- [src/llama-hparams.cpp](src/llama-hparams.cpp)
- [src/llama-hparams.h](src/llama-hparams.h)
- [src/llama-model-saver.cpp](src/llama-model-saver.cpp)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/llama-vocab.cpp](src/llama-vocab.cpp)
- [src/llama-vocab.h](src/llama-vocab.h)
- [src/models/models.h](src/models/models.h)
- [tests/fusion/MTL.csv](tests/fusion/MTL.csv)
- [tests/test-llama-archs.cpp](tests/test-llama-archs.cpp)
- [tools/mtmd/requirements.txt](tools/mtmd/requirements.txt)

</details>



## Purpose and Scope

This page describes the HuggingFace-to-GGUF conversion architecture implemented in `convert_hf_to_gguf.py`, the `ModelBase` class hierarchy within the `conversion/` package, tensor mapping strategies in `gguf-py/gguf/tensor_mapping.py`, modular architecture handlers, model-conversion examples, and Python environment dependency configurations.

For GGUF format binary specifications and metadata keys, see section [7.1](). For downstream quantization techniques applied after conversion, see section [7.3]().

Sources: [convert_hf_to_gguf.py:1-167](), [gguf-py/gguf/tensor_mapping.py:8-146]()

---

## System Overview and Entry Point

The conversion pipeline begins with `convert_hf_to_gguf.py`, which parses command-line arguments, loads HuggingFace model directories or remote repositories, reads `config.json`, resolves the target architecture, and instantiates the appropriate conversion class [convert_hf_to_gguf.py:48-167].

```mermaid
flowchart TD
    CLI["convert_hf_to_gguf.py"] --> ParseArgs["parse_args()"]
    ParseArgs --> LoadConfig["AutoConfig.from_pretrained()"]
    LoadConfig --> GetArch["get_model_architecture()"]
    GetArch --> GetClass["get_model_class()"]
    GetClass --> ModelInst["ModelBase.__init__()"]
    ModelInst --> IndexTensors["index_tensors()"]
    IndexTensors --> WriteGGUF["GGUFWriter"]
```

Sources: [convert_hf_to_gguf.py:48-167]()

---

## ModelBase Hierarchy and Conversion Modules

The base class `ModelBase` defined in the `conversion/` package enforces initialization guards, manages hyperparameter mappings (`self.hparams`), and handles lazy tensor loading via PyTorch/Safetensors. Specialized model architectures inherit from `ModelBase` or intermediate classes like `TextModel` / `MmprojModel` and register themselves using internal decorators.

```mermaid
classDiagram
    class ModelBase {
        +dict hparams
        +dict model_tensors
        +GGUFWriter gguf_writer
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
    ModelBase <|-- TextModel
    ModelBase <|-- MmprojModel
```

Sources: [convert_hf_to_gguf.py:18-27]()

---

## Tensor Mapping and Transformations

Tensor renaming, transposition, and structural remapping are driven by `TensorNameMap` in `gguf-py/gguf/tensor_mapping.py`. This class maps HuggingFace tensor keys (such as `model.embed_tokens`, `self_attn.q_proj`, or `mlp.gate_proj`) to GGUF standard tensor enumeration names (`MODEL_TENSOR.TOKEN_EMBD`, `MODEL_TENSOR.ATTN_Q`, etc.).

```mermaid
flowchart TD
    HFTensors["HuggingFaceSafetensors"] --> TensorNameMap["TensorNameMap.get_name()"]
    TensorNameMap --> ModifyTensors["ModelBase.modify_tensors()"]
    ModifyTensors --> Fusions["--fuse-gate-up-exps / --fuse-qkv"]
    Fusions --> Writer["GGUFWriter.add_tensor()"]
```

Sources: [gguf-py/gguf/tensor_mapping.py:8-146](), [convert_hf_to_gguf.py:160-164]()

---

## Model Conversion Examples and Verification Scripts

The `examples/model-conversion/` directory provides example scripts, bash drivers, and semantic validation utilities to verify that converted GGUF models produce logits and intermediate outputs matching the original HuggingFace PyTorch models.

- **Causal Models**: `examples/model-conversion/scripts/causal/` contains scripts for running original HF models (`run-org-model.py`), converting models (`convert-model.sh`), running converted GGUF models, and comparing logits (`compare-logits.py`).
- **Embedding Models**: `examples/model-conversion/scripts/embedding/` provides pipelines for testing semantic equivalence of dense/embedding architectures.
- **Utils**: `examples/model-conversion/scripts/utils/` includes `semantic_check.py`, `check-nmse.py`, and `inspect-org-model.py` for calculating normalized mean squared error (NMSE) between model outputs.

Sources: [tests/test-llama-archs.cpp:34-49]()

---

## Requirements and Environment Configuration

Model conversion relies on Python dependencies specified in requirements files and Nix derivations:
- **Conversion Requirements**: `requirements/requirements-convert_hf_to_gguf.txt` specifies packages such as `torch`, `transformers`, `numpy`, `sentencepiece`, `protobuf`, and `gguf`.
- **Update Utility Requirements**: `requirements/requirements-convert_hf_to_gguf_update.txt` provisions dependencies for pre-tokenizer hash generation scripts (`convert_hf_to_gguf_update.py`).

Sources: [convert_hf_to_gguf_update.py:1-71]()

---

# Page: Quantization Techniques

# Quantization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/imatrix-loader.cpp](common/imatrix-loader.cpp)
- [common/imatrix-loader.h](common/imatrix-loader.h)
- [src/llama-impl.cpp](src/llama-impl.cpp)
- [src/llama-impl.h](src/llama-impl.h)
- [src/llama-mmap.cpp](src/llama-mmap.cpp)
- [src/llama-mmap.h](src/llama-mmap.h)
- [src/llama-model-loader.cpp](src/llama-model-loader.cpp)
- [src/llama-model-loader.h](src/llama-model-loader.h)
- [src/llama-quant.cpp](src/llama-quant.cpp)
- [tests/test-llama-mmap.cpp](tests/test-llama-mmap.cpp)
- [tools/imatrix/README.md](tools/imatrix/README.md)
- [tools/imatrix/imatrix.cpp](tools/imatrix/imatrix.cpp)
- [tools/quantize/quantize.cpp](tools/quantize/quantize.cpp)

</details>



## Purpose and Scope

This page describes how `llama.cpp` represents quantized weights, how the `llama-quantize` and `llama-imatrix` tools fit into the model pipeline, and the size, quality, and runtime tradeoffs exposed by the available formats [tools/quantize/quantize.cpp:21-138](), [tools/imatrix/imatrix.cpp:26-93](), [src/llama-quant.cpp:17-41]().

Sources: [tools/quantize/quantize.cpp:21-138](), [tools/imatrix/imatrix.cpp:26-93](), [src/llama-quant.cpp:17-41]()

---

## Quantization Architecture Overview

GGML quantized types represent groups of values using packed quant data and associated scale information. The `llama-quantize` tool exposes format selection, optional importance-matrix input, and controls for tensor types and model handling [tools/quantize/quantize.cpp:21-32](), [tools/quantize/quantize.cpp:121-138](), [src/llama-quant.cpp:17-41]().

### Data Flow: User Intent to Code Entities

The diagram associates user-facing tasks with the implementation entities visible in the codebase [tools/quantize/quantize.cpp:21-32](), [tools/quantize/quantize.cpp:121-138](), [src/llama-quant.cpp:17-41]().

**Diagram: Quantization tool and GGML format entities**

```mermaid
graph TD
    UserTask["Choose a quantization type"]
    QuantCLI["tools/quantize/quantize.cpp"]
    QuantOptions["QUANT_OPTIONS"]
    QuantParams["llama_model_quantize_params"]
    TensorCategories["tensor_category"]
    QuantState["quantize_state_impl"]
    GGUFModel["Quantized GGUF model"]

    UserTask --> QuantCLI
    QuantCLI --> QuantOptions
    QuantCLI --> QuantParams
    QuantParams --> TensorCategories
    TensorCategories --> QuantState
    QuantState --> GGUFModel
```

Sources: [tools/quantize/quantize.cpp:21-32](), [tools/quantize/quantize.cpp:34-75](), [tools/quantize/quantize.cpp:121-138](), [src/llama-quant.cpp:17-41](), [src/llama-quant.cpp:182-203]()

---

## Quantization Types and Formats

`tools/quantize/quantize.cpp` defines `QUANT_OPTIONS`, mapping command-line names to `llama_ftype` values and short descriptions [tools/quantize/quantize.cpp:28-75]().

| Format family | Examples in `QUANT_OPTIONS` | Notes visible in the implementation |
|---|---|---|
| Integer and block quantization | `Q1_0`, `Q2_0`, `Q4_0`, `Q4_1`, `Q5_0`, `Q5_1`, `Q8_0` | Nominal bits-per-weight descriptions for formats [tools/quantize/quantize.cpp:34-41](), [tools/quantize/quantize.cpp:68-69]() |
| K-quants | `Q2_K`, `Q3_K_S`, `Q3_K_M`, `Q3_K_L`, `Q4_K_S`, `Q4_K_M`, `Q5_K_S`, `Q5_K_M`, `Q6_K` | Size variants; `Q3_K` and `Q4_K` are aliases for medium variants [tools/quantize/quantize.cpp:50-68]() |
| Importance formats | `IQ1_S`, `IQ1_M`, `IQ2_XXS`, `IQ2_XS`, `IQ2_S`, `IQ2_M`, `IQ3_XXS`, `IQ3_XS`, `IQ3_S`, `IQ3_M`, `IQ4_NL`, `IQ4_XS` | Non-linear and importance-matrix optimized quantization formats [tools/quantize/quantize.cpp:42-47](), [tools/quantize/quantize.cpp:52-61]() |
| Ternary and FP4 formats | `TQ1_0`, `TQ2_0`, `MXFP4_MOE`, `NVFP4` | Ternary formats and MXFP4 MoE; model loader also recognizes NVFP4 [tools/quantize/quantize.cpp:39-49](), [src/llama-model-loader.cpp:47-50]() |
| Higher-precision and copy modes | `F16`, `BF16`, `F32`, `COPY` | Copies tensors without quantizing them [tools/quantize/quantize.cpp:70-75]() |

Sources: [tools/quantize/quantize.cpp:28-75](), [src/llama-model-loader.cpp:47-50]()

---

## The `llama-quantize` Tool

`tools/quantize/quantize.cpp` documents command-line usage including input model path, optional output model path, quantization type, and thread count [tools/quantize/quantize.cpp:121-126]().

### Key Features and Parameters

| Option | Purpose documented by the tool |
|---|---|
| `--imatrix file_name` | Supply an importance matrix for quantization optimizations [tools/quantize/quantize.cpp:134-138]() |
| `--allow-requantize` | Permit requantizing tensors that are already quantized; warns against quality degradation [tools/quantize/quantize.cpp:127-130]() |
| `--leave-output-tensor` | Leave `output.weight` un(re)quantized to protect quality [tools/quantize/quantize.cpp:131-134]() |
| `--pure` | Disable K-quant mixtures and quantize all tensors to the same type [tools/quantize/quantize.cpp:134-135]() |
| `--tensor-type` and related options | Fine-grained tensor type overrides and tensor-type-file options [tools/quantize/quantize.cpp:121-125]() |

### Tensor Categorization

`src/llama-quant.cpp` defines broad `tensor_category` values to avoid repeated string matching in quantization logic via `tensor_get_category()` [src/llama-quant.cpp:24-41](), [src/llama-quant.cpp:106-163]().

| Category | Name matching or role shown in the source |
|---|---|
| `TOKEN_EMBD` | `token_embd.weight` or `per_layer_token_embd.weight` [src/llama-quant.cpp:106-109](), [src/llama-quant.cpp:121-127]() |
| `OUTPUT` | `output.weight` [src/llama-quant.cpp:111-113](), [src/llama-quant.cpp:121-124]() |
| Attention categories | `attn_qkv`, `attn_qkv_gate`, `attn_kv_b`, `attn_v`, `attn_k`, `attn_q`, `attn_output` [src/llama-quant.cpp:128-146]() |
| FFN categories | `ffn_up`, `ffn_gate`, `ffn_latent`, `ffn_down` [src/llama-quant.cpp:147-162]() |
| `OTHER` | Fallback category when no listed name pattern matches [src/llama-quant.cpp:159-163]() |

Sources: [tools/quantize/quantize.cpp:28-138](), [src/llama-quant.cpp:17-163](), [src/llama-quant.cpp:182-204]()

---

## Importance Matrix (`imatrix`)

The `llama-imatrix` tool collects per-tensor activation statistics through `IMatrixCollector` [tools/imatrix/imatrix.cpp:36-93]().

### Generation and Use

`IMatrixCollector::collect_imatrix()` handles collection, `save_imatrix()` and `save_imatrix_legacy()` manage persistence, and `load_imatrix()` handles loading [tools/imatrix/imatrix.cpp:69-79]().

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

## Quality and Performance Tradeoffs

Quantization format selection trades model storage size for representational precision. 

### Example Format Metrics in the Tool

| Format | Tool description example |
|---|---|
| `Q4_0` | `4.34G`, `+0.4685 ppl @ Llama-3-8B` [tools/quantize/quantize.cpp:37-37]() |
| `Q4_1` | `4.78G`, `+0.4511 ppl @ Llama-3-8B` [tools/quantize/quantize.cpp:38-38]() |
| `Q4_K_M` | `4.58G`, `+0.1754 ppl @ Llama-3-8B` [tools/quantize/quantize.cpp:63-64]() |
| `Q5_K_M` | `5.33G`, `+0.0569 ppl @ Llama-3-8B` [tools/quantize/quantize.cpp:65-67]() |
| `Q8_0` | `7.96G`, `+0.0026 ppl @ Llama-3-8B` [tools/quantize/quantize.cpp:68-69]() |
| `F16` | `14.00G`, `+0.0020 ppl @ Mistral-7B` [tools/quantize/quantize.cpp:70-70]() |
| `F32` | `26.00G @ 7B` [tools/quantize/quantize.cpp:72-72]() |

Sources: [tools/quantize/quantize.cpp:34-75](), [tools/quantize/quantize.cpp:127-138]()

---

## Additional Diagrams

### Bridging User Commands to Importance-Matrix Code Entities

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

- [common/arg.h](common/arg.h)
- [common/download.cpp](common/download.cpp)
- [common/download.h](common/download.h)
- [common/file-lock.cpp](common/file-lock.cpp)
- [common/file-lock.h](common/file-lock.h)
- [common/hf-cache.cpp](common/hf-cache.cpp)
- [common/hf-cache.h](common/hf-cache.h)
- [common/preset.cpp](common/preset.cpp)
- [common/preset.h](common/preset.h)
- [docs/preset.md](docs/preset.md)
- [tests/test-arg-parser.cpp](tests/test-arg-parser.cpp)

</details>



## Purpose and Scope

This page describes the code paths visible in the supplied sources for model acquisition and management: Hugging Face (HF) cache paths and download primitives, download-plan types, GGUF split-file interfaces, and INI presets, along with server-side model status management and unfinished download tracking. `[common/download.h:53-105]()`, `[common/download.h:125-164]`, `[common/hf-cache.cpp:30-67]()`, `[common/preset.h:19-47]()`, `[tools/server/server-models.h:35-148]()`

Sources: `[common/download.h:53-105]()`, `[common/download.h:125-164]()`, `[common/hf-cache.cpp:30-67]()`, `[common/preset.h:19-47]()`, `[tools/server/server-models.h:35-148]()`

---

## Model Acquisition Parameters and Interfaces

The supplied headers define the acquisition interfaces used by the common download layer. `common_download_opts` carries a bearer token, extra headers, an offline flag, options for downloading selected sidecars, and an optional progress callback. A `common_download_hf_plan` represents a primary HF file, model files, and optional sidecars including `mmproj`, `mtp`, `eagle3`, `dflash`, `dspark`, and `preset`. `[common/download.h:53-64]()`, `[common/download.h:125-149]()`

`common_download_split_repo_tag` is declared to split a repository string such as `user/repo:tag` into a repository and optional tag; its implementation validates the repository shape and returns the two parts. `[common/download.h:39-42]()`, `[common/download.cpp:71-79]()`

| Interface | Role |
|---|---|
| `common_download_opts` | Download credentials, headers, offline selection, sidecar selection, callback. `[common/download.h:53-64]()` |
| `common_download_hf_plan` | Primary file, model files, sidecars, and optional preset file. `[common/download.h:125-135]()` |
| `common_download_task` | A URL, local path, options, completion callback, and optional HF-cache metadata. `[common/download.h:66-81]()` |
| `common_download_get_hf_plan` | Declared planner taking a model description and download options. `[common/download.h:135]()` |
| `common_download_run_tasks` | Declared task runner. `[common/download.h:83]()` |
| `common_download_get_all_parts` | Declared helper that returns parts for a multi-part GGUF URL, or the single URL otherwise. `[common/download.h:85-86]()` |

Sources: `[common/download.cpp:71-79]()`, `[common/download.h:39-42]()`, `[common/download.h:53-86]()`, `[common/download.h:125-149]()`

### Diagram: Acquisition Request to Download Interfaces

Title: "Acquisition Request to Download Interfaces"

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

Sources: `[common/download.cpp:71-79]()`, `[common/download.h:53-86]()`, `[common/download.h:125-149]()`

---

## Hugging Face Download and Cache

### Cache location and repository paths

`hf_cache::get_cache_path()` returns the UTF-8 representation of the cache directory selected by `get_cache_directory()`. The directory selection checks these environment variables in order: `LLAMA_CACHE`, `HF_HUB_CACHE`, `HUGGINGFACE_HUB_CACHE`, `HF_HOME`, `XDG_CACHE_HOME`, and the platform home-directory variable. For `HF_HOME`, `XDG_CACHE_HOME`, and the home directory, the implementation appends the corresponding Hub subdirectory. If no path can be determined, it throws a runtime error. `[common/hf-cache.cpp:34-67]()`

HF repository identifiers are translated to cache folder names by replacing `/` with `--` and adding the `models--` prefix. The inverse helper recognizes that prefix and changes `--` back to `/`. `[common/hf-cache.cpp:69-88]()`

| Cache input | Resulting base path |
|---|---|
| `LLAMA_CACHE` | The environment-provided path. `[common/hf-cache.cpp:34-50]()` |
| `HF_HUB_CACHE` or `HUGGINGFACE_HUB_CACHE` | The environment-provided path. `[common/hf-cache.cpp:39-50]()` |
| `HF_HOME` | The environment path plus `hub`. `[common/hf-cache.cpp:39-50]()` |
| `XDG_CACHE_HOME` | The environment path plus `huggingface/hub`. `[common/hf-cache.cpp:39-50]()` |
| Home-directory fallback | `.cache/huggingface/hub` below the home directory. `[common/hf-cache.cpp:39-59]()` |

Sources: `[common/hf-cache.cpp:34-88]()`

### Repository, token, commit, and lock validation

The HF cache code validates repository identifiers before using them in cache and lock paths. A repository ID must be non-empty, no longer than 256 characters, contain exactly one slash, and use the permitted alphanumeric, underscore, slash, dot, and hyphen structure. HF tokens are accepted for authorization only when they match the expected `hf_` prefix and length/character constraints. Commit identifiers must be 40 hexadecimal characters; object IDs may be 40 or 64 hexadecimal characters. `[common/hf-cache.cpp:90-163]()`

`hf_cache::get_lock_path()` returns an empty path for invalid repository IDs or object IDs. For valid inputs it constructs a lock path under `.locks/<repo-folder>/<oid>.lock` within the cache. The function is documented as a pure path computation that creates nothing. `[common/hf-cache.cpp:165-171]()`, `[common/hf-cache.h:30-32]()`

### HF API requests and authentication

The internal `api_get()` constructs an HTTP client and sends a `User-Agent` and JSON `Accept` header. It adds a bearer `Authorization` header only for a token accepted by `is_valid_hf_token`; an invalid non-empty token produces a warning and authentication is disabled. A successful HTTP 200 response is parsed as JSON; other responses raise a runtime error. `[common/hf-cache.cpp:184-213]()`

`get_repo_commit()` begins resolving a repository reference through the model endpoint’s `api/models/<repo>/refs` route. The available excerpt shows that it uses `api_get()` and begins checking the returned `branches` field, but does not include the remainder of the resolution logic. `[common/hf-cache.cpp:215-222]()`

### Download progress and partial-file handling

The download layer uses `common_download_progress` to carry the URL, downloaded byte count, total byte count, and cached status. Callbacks receive start, update, and completion events; they can also report cancellation. `[common/download.h:14-28]()`

`ProgressBar` implements the callback interface. It extracts a filename from the URL, truncates long names for display, and updates progress output only when the total size is known and standard output is a TTY. Its state for multiple simultaneous progress lines is protected by a mutex. `[common/download.cpp:81-173]()`

The shown portion of `common_pull_file()` opens the temporary path in binary append mode. When resuming a ranged download with existing bytes, it sends a `Range` header. A resume response other than HTTP 206 is rejected; for HTTP 416 or HTTP 200, the temporary file is removed so a later attempt can start over. A fresh request expects HTTP 200. `[common/download.cpp:175-211]()`

`write_etag()` writes an ETag to `<path>.etag` using `fs_write_atomic()`. `read_etag()` reads the first line of that sidecar file when it exists, returning an empty string when it does not. `[common/download.cpp:43-65]()`

Sources: `[common/download.cpp:43-65]()`, `[common/download.cpp:81-173]()`, `[common/download.cpp:175-211]()`, `[common/download.h:14-28]()`, `[common/hf-cache.cpp:90-171]()`, `[common/hf-cache.cpp:184-222]()`, `[common/hf-cache.h:30-37]()`

### Diagram: HF Cache and Download Code Mapping

Title: "HF Cache and Download Code Mapping"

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

Sources: `[common/download.cpp:43-65]()`, `[common/download.cpp:175-211]()`, `[common/download.h:66-81]()`, `[common/hf-cache.cpp:34-88]()`, `[common/hf-cache.cpp:121-171]()`, `[common/hf-cache.cpp:184-213]`, `[common/hf-cache.h:11-37]()`

---

## Server-Side Model Management and Unfinished Downloads

The server model management subsystem (`tools/server/server-models.h`) tracks model lifecycle states and handles interrupted or incomplete background downloads.

### Model States and Sources
The server defines `server_model_status` to track models through download, load, execution, and sleep states:
- `SERVER_MODEL_STATUS_DOWNLOADING`: Model assets are actively being fetched. `[tools/server/server-models.h:37]()`
- `SERVER_MODEL_STATUS_INCOMPLETE`: An unfinished download left partial files on disk. `[tools/server/server-models.h:38]()`
- `SERVER_MODEL_STATUS_DOWNLOADED`: Assets are fully present in cache. `[tools/server/server-models.h:39]()`
- `SERVER_MODEL_STATUS_UNLOADED`: Model is available but not active in memory. `[tools/server/server-models.h:40]()`
- `SERVER_MODEL_STATUS_LOADING`: Model subprocess is spawning and parsing weights. `[tools/server/server-models.h:41]()`
- `SERVER_MODEL_STATUS_LOADED`: Model is ready for inference. `[tools/server/server-models.h:42]()`
- `SERVER_MODEL_STATUS_SLEEPING`: Model instance is suspended or offloaded. `[tools/server/server-models.h:43]()`

Sources: `[tools/server/server-models.h:35-44]()`

### Unfinished Downloads Tracking
`server_unfinished_downloads` records metadata for downloads that did not complete, allowing the router to resume or clean up partial files (`server_unfinished_download`). Because partial files are named after content hashes, this record serves as the sole link between incomplete files and their target models. `[tools/server/server-models.h:115-158]()`

Sources: `[tools/server/server-models.h:115-158]()`

---

## Split GGUF and Multi-Part Asset Management

`common_download_get_all_parts()` is declared to return all parts when a URL identifies a multi-part GGUF file, and otherwise return the single file. `[common/download.h:85-86]()`

For GGUF file operations, `tools/gguf-split/gguf-split.cpp` defines split and merge operations and supports splitting by tensor count or maximum size. The CLI parser defaults to splitting and tensor-count mode when neither is specified, and rejects conflicting split modes or simultaneous split and merge selections. `[tools/gguf-split/gguf-split.cpp:29-50]()`, `[tools/gguf-split/gguf-split.cpp:92-169]()`

The downloader’s `common_download_task` can associate an HF file with its cache lock path and alternate snapshot path. Its `alt_path` is documented as an HF snapshot path that is also treated as cached. `[common/download.h:66-81]()`

Sources: `[common/download.h:66-86]()`, `[tools/gguf-split/gguf-split.cpp:29-50]()`, `[tools/gguf-split/gguf-split.cpp:92-169]()`

### Diagram: GGUF Parts and Split-Tool Code Mapping

Title: "GGUF Parts and Split-Tool Code Mapping"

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

Sources: `[common/download.h:85-86]()`, `[tools/gguf-split/gguf-split.cpp:29-50]()`, `[tools/gguf-split/gguf-split.cpp:92-180]()`

---

## The Preset System (`preset.ini`)

### Data model and supported operations

A `common_preset` stores a name and a map from `common_arg` to string values. It provides methods to convert the preset to CLI arguments or INI text, set/get/unset options by environment-variable key, merge another preset, and apply options to `common_params`. `[common/preset.h:19-47]()`

`common_preset_context` provides interfaces to load presets from an INI file, the cache, a models directory, or CLI arguments, and to cascade presets. `[common/preset.h:50-88]()`

### INI serialization and parameter application

`common_preset::to_args()` skips preset-only options. For flag options, a false value selects a negated argument if available, otherwise the flag is omitted. A single-value option appends its value; two-value options raise an exception. `[common/preset.cpp:37-79]()`

`common_preset::to_ini()` writes a section header using the preset name, then serializes each option using the option’s long-form argument with leading dashes removed. Newlines in values are escaped as a backslash followed by a newline. `[common/preset.cpp:81-94]()`

`common_preset::apply_to_params()` can apply all options or filter by handled environment-variable keys. It dispatches values through the option’s string, integer, boolean, or void handler. `[common/preset.cpp:142-168]()`

Sources: `[common/preset.cpp:37-94]()`, `[common/preset.cpp:142-201]()`, `[common/preset.h:19-88]()`

### Diagram: Preset Configuration to Runtime Parameters

Title: "Preset Configuration to Runtime Parameters"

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

Sources: `[common/preset.cpp:37-79]()`, `[common/preset.cpp:96-168]()`, `[common/preset.h:19-47]`, `[common/preset.h:50-88]()`

---

## Summary

The supplied code defines a common download interface with HF-specific planning and cache types, progress callbacks, task metadata, and a cache path compatible with Hugging Face Hub directory conventions. The visible downloader code includes resumable HTTP behavior and ETag sidecars. `[common/download.cpp:43-65]()`, `[common/download.cpp:175-211]()`, `[common/download.h:14-28]()`, `[common/download.h:53-86]()`, `[common/hf-cache.cpp:34-88]()`

GGUF part enumeration is exposed through `common_download_get_all_parts()`, while the standalone `gguf-split` tool supports split and merge operations with tensor-count or size-based selection. Presets map `common_arg` options to values and can be serialized, converted to arguments, or applied through parameter handlers. Server-side model management (`server_models`) augments this pipeline with lifecycle state tracking (`server_model_status`) and unfinished download recovery (`server_unfinished_downloads`). `[common/download.h:85-86]()`, `[tools/gguf-split/gguf-split.cpp:29-50]`, `[tools/gguf-split/gguf-split.cpp:92-169]()`, `[common/preset.cpp:37-79]()`, `[common/preset.cpp:142-168]()`, `[tools/server/server-models.h:35-158]()`

Sources: `[common/download.cpp:43-65]()`, `[common/download.cpp:175-211]()`, `[common/download.h:14-28]()`, `[common/download.h:53-86]()`, `[common/hf-cache.cpp:34-88]()`, `[common/preset.cpp:37-79]()`, `[common/preset.cpp:142-168]`, `[tools/gguf-split/gguf-split.cpp:29-50]()`, `[tools/gguf-split/gguf-split.cpp:92-169]()`, `[tools/server/server-models.h:35-158]()`

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/ngram-map.cpp](common/ngram-map.cpp)
- [common/ngram-map.h](common/ngram-map.h)
- [common/speculative.cpp](common/speculative.cpp)
- [common/speculative.h](common/speculative.h)
- [conversion/qwen.py](conversion/qwen.py)
- [docs/speculative.md](docs/speculative.md)
- [examples/speculative-simple/speculative-simple.cpp](examples/speculative-simple/speculative-simple.cpp)
- [src/models/dflash.cpp](src/models/dflash.cpp)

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

Sources: [common/speculative.cpp:1-12](), [common/speculative.h:1-25]()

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

Speculative decoding accelerates generation by producing candidate tokens and having the target model verify them. The codebase exposes multiple implementation types via `common_speculative_type_from_name_map`, including draft-model variants like EAGLE-3 (`draft-eagle3`) and block-diffusion models (`draft-dflash`, `draft-dspark`, `draft-dflash2`) handled by `llama_model_dflash`, alongside n-gram methods such as `common_ngram_simple_draft` [common/speculative.cpp:72-86](), [src/models/dflash.cpp:39-49](), [common/ngram-map.h:24-33](). 

Compatibility between target and draft models is verified prior to execution using `common_speculative_are_compatible` [common/speculative.cpp:108-124]().

### Diagram: Speculative Decoding from User Concept to Code Entities

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        DraftTypeConcept["Draft variants like EAGLE-3 or DFlash"]
        CompatConcept["Model vocabulary and token compatibility check"]
    end
    subgraph "Code_Entity_Space"
        TypeMap["common_speculative_type_from_name_map"]
        CompatFunc["common_speculative_are_compatible"]
        DFlashModel["llama_model_dflash"]
        NgramDraft["common_ngram_simple_draft"]
    end
    DraftTypeConcept --> TypeMap
    DraftTypeConcept --> DFlashModel
    DraftTypeConcept --> NgramDraft
    CompatConcept --> CompatFunc
```
Sources: [common/speculative.cpp:72-86](), [common/speculative.cpp:108-124](), [src/models/dflash.cpp:39-49](), [common/ngram-map.h:24-33]()

For details on draft-model compatibility, supported variants, configuration, and the generation loop, see [Speculative Decoding](#8.3). Public helper declarations include draft parameter access, drafting, processing, and acceptance operations [common/speculative.cpp:72-84]().

Sources: [common/speculative.cpp:72-84](), [common/speculative.cpp:106-122]()

---

## Multi-GPU and Distributed Inference

Multi-GPU and distributed inference covers approaches for executing models across devices or nodes, including tensor parallelism, pipeline parallelism, and the remote procedure call (`rpc`) backend managed via `ggml_backend_dev_t` device wrappers [common/speculative.cpp:88-98](). 

This page provides the entry point; the child page covers the execution model, device mapping, and setup. See [Multi-GPU and Distributed Inference](#8.4) for details.

Sources: [common/speculative.cpp:88-98]()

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

- [common/chat-auto-parser-generator.cpp](common/chat-auto-parser-generator.cpp)
- [common/chat-auto-parser-helpers.cpp](common/chat-auto-parser-helpers.cpp)
- [common/chat-auto-parser.h](common/chat-auto-parser.h)
- [common/chat-diff-analyzer.cpp](common/chat-diff-analyzer.cpp)
- [common/chat-peg-parser.cpp](common/chat-peg-parser.cpp)
- [common/chat-peg-parser.h](common/chat-peg-parser.h)
- [common/chat.cpp](common/chat.cpp)
- [common/chat.h](common/chat.h)
- [common/jinja/caps.cpp](common/jinja/caps.cpp)
- [common/jinja/caps.h](common/jinja/caps.h)
- [common/json-schema-to-grammar.cpp](common/json-schema-to-grammar.cpp)
- [common/json-schema-to-grammar.h](common/json-schema-to-grammar.h)
- [common/parsers/cohere2moe.cpp](common/parsers/cohere2moe.cpp)
- [common/parsers/lfm2.cpp](common/parsers/lfm2.cpp)
- [common/peg-parser.cpp](common/peg-parser.cpp)
- [common/peg-parser.h](common/peg-parser.h)
- [docs/backend/CUDA-FEDORA.md](docs/backend/CUDA-FEDORA.md)
- [grammars/README.md](grammars/README.md)
- [models/templates/poolside-Laguna-S-2.1.jinja](models/templates/poolside-Laguna-S-2.1.jinja)
- [src/llama-grammar.cpp](src/llama-grammar.cpp)
- [src/llama-grammar.h](src/llama-grammar.h)
- [tests/peg-parser/test-basic.cpp](tests/peg-parser/test-basic.cpp)
- [tests/peg-parser/test-gbnf-generation.cpp](tests/peg-parser/test-gbnf-generation.cpp)
- [tests/peg-parser/test-json-parser.cpp](tests/peg-parser/test-json-parser.cpp)
- [tests/peg-parser/test-python-dict-parser.cpp](tests/peg-parser/test-python-dict-parser.cpp)
- [tests/peg-parser/test-unicode.cpp](tests/peg-parser/test-unicode.cpp)
- [tests/test-chat-auto-parser.cpp](tests/test-chat-auto-parser.cpp)
- [tests/test-chat-peg-parser.cpp](tests/test-chat-peg-parser.cpp)
- [tests/test-chat.cpp](tests/test-chat.cpp)
- [tests/test-grammar-integration.cpp](tests/test-grammar-integration.cpp)
- [tests/test-grammar-parser.cpp](tests/test-grammar-parser.cpp)
- [tests/test-json-schema-to-grammar.cpp](tests/test-json-schema-to-grammar.cpp)
- [tests/test-llama-grammar.cpp](tests/test-llama-grammar.cpp)

</details>



## Purpose and Scope

This page describes how `llama.cpp` constrains generated model output using GBNF (GGML BNF) grammars, how JSON schemas are translated into GBNF via `common/json-schema-to-grammar.cpp` [common/json-schema-to-grammar.cpp:1-43](), and how chat templates, function calling, and structured tool use integrate with PEG parsing and grammar infrastructure [common/chat.h:1-155](). It details the underlying grammar representation (`src/llama-grammar.h` [src/llama-grammar.h:12-154]()), parser routines (`src/llama-grammar.cpp` [src/llama-grammar.cpp:1-206]()), automated chat prompt parsers (`common/chat-auto-parser-generator.cpp` [common/chat-auto-parser-generator.cpp:1-96]()), and integration tests (`tests/test-grammar-integration.cpp` [tests/test-grammar-integration.cpp:1-187]()).

Sources: [src/llama-grammar.h:12-154](), [src/llama-grammar.cpp:1-206](), [common/json-schema-to-grammar.cpp:1-43](), [common/chat.h:1-155](), [common/chat-auto-parser-generator.cpp:1-96](), [tests/test-grammar-integration.cpp:1-187]()

---

## GBNF Grammar Specification

GBNF is a formal grammar format used to constrain model generation token-by-token. A grammar consists of named production rules, where `root` serves as the mandatory starting rule describing the complete output.

### Syntax Components

| Component | Meaning |
|---|---|
| Rule | A production rule such as `move ::= ...`; rule names are non-terminals. |
| Literal | A quoted sequence of characters, such as `"O-O"`. |
| Character range | Sets or ranges like `[NBKQR]` or `[1-9]`, supporting negation (e.g., `[^\n]`). |
| Alternative | `|` separates acceptable alternatives. Parentheses group sequences. |
| Repetition | `*`, `+`, and `?` for zero-or-more, one-or-more, and optional elements; `{m}`, `{m,}`, and `{m,n}` for bounded repetition [common/json-schema-to-grammar.cpp:18-43](). |
| Token terminal | `<[token-id]>` matches a specific vocabulary token ID [src/llama-grammar.cpp:188-206](). |
| Comment | `#` begins line comments [src/llama-grammar.cpp:127-140](). |

Sources: [src/llama-grammar.cpp:127-206](), [common/json-schema-to-grammar.cpp:18-43]()

---

## GBNF Implementation in `llama.cpp`

The runtime grammar engine manages active parse stacks, UTF-8 state, and token acceptance rules.

### Core Types and Interface

- **`llama_gretype`**: Enumerates grammar element types, such as rule endings, alternatives, rule references, character terminals/ranges, and token matches [src/llama-grammar.h:14-46]().
- **`llama_grammar_element`**: Structure storing an element type and its associated integer value (Unicode code point, rule ID, or token ID) [src/llama-grammar.h:48-51]().
- **`llama_grammar_parser`**: Parses text-based GBNF rules into internal symbol tables and element vectors [src/llama-grammar.h:87-120]().
- **`llama_grammar`**: Manages runtime validation stacks, vocabulary bindings, and optional grammar triggers (`trigger_buffer`, `trigger_tokens`) [src/llama-grammar.h:129-154]().

Sources: [src/llama-grammar.h:14-154](), [src/llama-grammar.cpp:1-206]()

### Diagram: Grammar Text to Runtime Entities

```mermaid
flowchart "GrammarConversion"
subgraph "NaturalLanguageSpace"
GBNFText["GBNF_Production_Rules"]
RootRule["Root_Rule_Definition"]
end
subgraph "CodeEntitySpace"
Parser["llama_grammar_parser"]
Grammar["llama_grammar"]
Elements["llama_grammar_element"]
Accept["llama_grammar_accept_token"]
end
GBNFText --> Parser
RootRule --> Parser
Parser --> Elements
Elements --> Grammar
Grammar --> Accept
```

Sources: [src/llama-grammar.h:87-120](), [src/llama-grammar.cpp:1-120]()

---

## JSON Schema to GBNF Conversion

JSON schemas are translated directly into GBNF production rules to enforce structured JSON outputs (such as tool call arguments or constrained responses).

### Conversion Logic

- **Integer Bounds (`build_min_max_int`)**: Converts numeric constraints (`minimum`, `maximum`) into precise character class rules representing digit ranges [common/json-schema-to-grammar.cpp:45-127]().
- **Repetitions (`build_repetition`)**: Generates bounded or unbounded array item rules with optional separators [common/json-schema-to-grammar.cpp:18-43]().
- **Schema Validation Tests**: Verified through automated test suites [tests/test-json-schema-to-grammar.cpp:25-63]().

Sources: [common/json-schema-to-grammar.cpp:18-127](), [tests/test-json-schema-to-grammar.cpp:25-63]()

### Diagram: Schema Conversion and Validation

```mermaid
flowchart "SchemaConversion"
subgraph "NaturalLanguageSpace"
JsonSchema["JSON_Schema_Document"]
IntegerLimits["Numeric_Min_Max_Constraints"]
end
subgraph "CodeEntitySpace"
JsonSchemaToGrammar["json_schema_to_grammar"]
Builder["common_grammar_builder"]
GrammarObj["llama_grammar"]
end
JsonSchema --> JsonSchemaToGrammar
IntegerLimits --> JsonSchemaToGrammar
JsonSchemaToGrammar --> Builder
Builder --> GrammarObj
```

Sources: [common/json-schema-to-grammar.cpp:18-43](), [tests/test-json-schema-to-grammar.cpp:25-63]()

---

## Chat Templates, Function Calling, and Tool Use

Chat prompt generation and tool calling integrate deeply with PEG parsers and Jinja template analysis (`common/chat.h` [common/chat.h:1-155](), `common/chat-auto-parser-generator.cpp` [common/chat-auto-parser-generator.cpp:1-96]()).

### Key Components

- **`common_chat_template`**: Encapsulates the compiled Jinja program (`jinja::program`), capability flags, and differential analysis results (`autoparser`) [common/chat.h:60-88]().
- **`peg_generator::generate_parser`**: Automatically inspects chat templates to build corresponding PEG parsing rules and dynamic GBNF grammars when tools or JSON response schemas are requested [common/chat-auto-parser-generator.cpp:23-96]().
- **Quote and Literal Normalization**: `normalize_quotes_to_json` in `common/chat-peg-parser.cpp` normalizes Python-style single quotes and literals into valid JSON during output streaming [common/chat-peg-parser.cpp:84-192]().

Sources: [common/chat.h:60-88](), [common/chat-auto-parser-generator.cpp:23-96](), [common/chat-peg-parser.cpp:84-192]()

---

## Grammar Integration Testing

Integration tests ensure that GBNF grammars correctly filter token streams.

### Key Testing Functions

- **`build_grammar()`**: Instantiates a `llama_grammar` object from string rules using `llama_grammar_init_impl()` [tests/test-grammar-integration.cpp:18-24]().
- **`match_string()`**: Sequentially feeds token IDs and pieces via `llama_grammar_accept_token()` to verify grammar completion [tests/test-grammar-integration.cpp:87-114]().

Sources: [tests/test-grammar-integration.cpp:1-187]()

---

## The `grammars/` Directory

The `grammars/` directory in the repository root contains pre-written GBNF grammar files for common tasks, such as JSON objects (`json.gbnf`), JSON arrays (`json_arr.gbnf`), arithmetic expressions (`arithmetic.gbnf`), chess moves (`chess.gbnf`), and PEG/action parsing utilities. These can be loaded directly via command-line flags like `--grammar-file`.

Sources: [grammars/README.md:1-50]()

---

# Page: Flash Attention and Optimizations

# Flash Attention and Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/fattn-common.cuh](ggml/src/ggml-cuda/fattn-common.cuh)
- [ggml/src/ggml-cuda/fattn-mma-f16.cuh](ggml/src/ggml-cuda/fattn-mma-f16.cuh)
- [ggml/src/ggml-cuda/fattn-tile.cu](ggml/src/ggml-cuda/fattn-tile.cu)
- [ggml/src/ggml-cuda/fattn-tile.cuh](ggml/src/ggml-cuda/fattn-tile.cuh)
- [ggml/src/ggml-cuda/fattn-vec.cuh](ggml/src/ggml-cuda/fattn-vec.cuh)
- [ggml/src/ggml-cuda/fattn.cu](ggml/src/ggml-cuda/fattn.cu)
- [ggml/src/ggml-cuda/gated_delta_net.cu](ggml/src/ggml-cuda/gated_delta_net.cu)
- [ggml/src/ggml-cuda/gated_delta_net.cuh](ggml/src/ggml-cuda/gated_delta_net.cuh)
- [ggml/src/ggml-cuda/lightning-indexer.cu](ggml/src/ggml-cuda/lightning-indexer.cu)
- [ggml/src/ggml-cuda/lightning-indexer.cuh](ggml/src/ggml-cuda/lightning-indexer.cuh)
- [ggml/src/ggml-cuda/template-instances/generate_cu_files.py](ggml/src/ggml-cuda/template-instances/generate_cu_files.py)
- [ggml/src/ggml-cuda/topk-moe.cu](ggml/src/ggml-cuda/topk-moe.cu)
- [ggml/src/ggml-cuda/topk-moe.cuh](ggml/src/ggml-cuda/topk-moe.cuh)
- [ggml/src/ggml-metal/kernels/fa_aux.metal](ggml/src/ggml-metal/kernels/fa_aux.metal)
- [ggml/src/ggml-sycl/fattn-mkl.cpp](ggml/src/ggml-sycl/fattn-mkl.cpp)
- [ggml/src/ggml-sycl/fattn-onednn.cpp](ggml/src/ggml-sycl/fattn-onednn.cpp)
- [ggml/src/ggml-sycl/fattn-onednn.hpp](ggml/src/ggml-sycl/fattn-onednn.hpp)
- [ggml/src/ggml-sycl/fattn-sparse.cpp](ggml/src/ggml-sycl/fattn-sparse.cpp)
- [ggml/src/ggml-sycl/fattn-sparse.hpp](ggml/src/ggml-sycl/fattn-sparse.hpp)
- [ggml/src/ggml-sycl/fattn.cpp](ggml/src/ggml-sycl/fattn.cpp)
- [ggml/src/ggml-sycl/fattn.hpp](ggml/src/ggml-sycl/fattn.hpp)
- [ggml/src/ggml-sycl/memtrace.cpp](ggml/src/ggml-sycl/memtrace.cpp)
- [ggml/src/ggml-sycl/memtrace.hpp](ggml/src/ggml-sycl/memtrace.hpp)
- [ggml/src/ggml-vulkan/vulkan-shaders/fa_types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/fa_types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl](ggml/src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl](ggml/src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp](ggml/src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp)

</details>



## Purpose and Scope

This page describes Flash Attention kernels, fused operations, and related performance optimizations in `llama.cpp`. It covers CUDA, Vulkan, and SYCL backend implementations, mask compaction, tiled computation, quantized K/V handling, continuous batching, and context shifting. 

Sources: [ggml/src/ggml-cuda/fattn.cu:8-152](), [ggml/src/ggml-cuda/fattn-common.cuh:9-85](), [ggml/src/ggml-sycl/fattn.cpp:97-112](), [ggml/src/ggml-sycl/fattn-onednn.cpp:43-122](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:1-68]()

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
        VKPREFILL["flash_attn.comp"]
        VKCM1["flash_attn_cm1.comp"]
        VKCM2["flash_attn_cm2.comp"]
    end

    INPUTS --> OP
    OP --> EXTRA
    SPARSE --> COMPACT
    COMPACT --> SPARSEK
    TUNING --> CONFIG
    FA --> SYCLDISPATCH
    SYCLDISPATCH --> ONEDNN
    FA --> VKPREFILL
    FA --> VKCM1
    FA --> VKCM2
```
Sources: [ggml/src/ggml-cuda/fattn-common.cuh:47-85](), [ggml/src/ggml-cuda/fattn.cu:106-152](), [ggml/src/ggml-sycl/fattn.cpp:97-140](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:1-68](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:1-57]()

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

Vulkan Flash Attention relies on compute shaders (`flash_attn.comp`, `flash_attn_cm1.comp`, `flash_attn_cm2.comp`) [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:1-68](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:1-57](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:1-60](). These shaders make extensive use of GLSL extensions like `GL_KHR_cooperative_matrix` and `GL_EXT_shader_16bit_storage` to perform matrix multiplication and online softmax accumulation in shared memory (SLM) [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:1-18](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:1-18]().

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:1-68](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:1-57](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:1-60]()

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
        VK_PREFILL["flash_attn.comp"]
        VK_CM1["flash_attn_cm1.comp"]
        VK_CM2["flash_attn_cm2.comp"]
    end

    OPERATION --> GGML_OP
    ONEAPI --> ONEDNN_SUP
    ONEAPI --> ONEDNN_FN
    SPARSE --> COMPACT_FN
    COMPACT_FN --> SPARSE_KERNEL
    TUNING --> CONFIG_STRUCT
    CONFIG_STRUCT --> CFG_AMPERE
    OPERATION --> VK_PREFILL
    OPERATION --> VK_CM1
    OPERATION --> VK_CM2
```
Sources: [ggml/src/ggml-cuda/fattn-common.cuh:9-42](), [ggml/src/ggml-cuda/fattn.cu:8-126](), [ggml/src/ggml-cuda/fattn-mma-f16.cuh:8-90](), [ggml/src/ggml-sycl/fattn-onednn.cpp:43-122](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:1-68](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:1-57]()

---

# Page: Speculative Decoding

# Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/ngram-cache.cpp](common/ngram-cache.cpp)
- [common/ngram-cache.h](common/ngram-cache.h)
- [common/ngram-map.cpp](common/ngram-map.cpp)
- [common/ngram-map.h](common/ngram-map.h)
- [common/speculative.cpp](common/speculative.cpp)
- [common/speculative.h](common/speculative.h)
- [conversion/qwen.py](conversion/qwen.py)
- [docs/speculative.md](docs/speculative.md)
- [examples/embedding/embedding.cpp](examples/embedding/embedding.cpp)
- [examples/lookahead/lookahead.cpp](examples/lookahead/lookahead.cpp)
- [examples/lookup/lookup-create.cpp](examples/lookup/lookup-create.cpp)
- [examples/lookup/lookup-stats.cpp](examples/lookup/lookup-stats.cpp)
- [examples/lookup/lookup.cpp](examples/lookup/lookup.cpp)
- [examples/parallel/parallel.cpp](examples/parallel/parallel.cpp)
- [examples/retrieval/retrieval.cpp](examples/retrieval/retrieval.cpp)
- [examples/speculative-simple/speculative-simple.cpp](examples/speculative-simple/speculative-simple.cpp)
- [examples/speculative/speculative.cpp](examples/speculative/speculative.cpp)
- [src/models/dflash.cpp](src/models/dflash.cpp)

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

---

## MTP, EAGLE3, DFLASH, and DSPARK

Advanced architectures incorporate speculative mechanisms directly into the model graph or leverage staging APIs:
* **MTP (Multi-Token Prediction):** Uses staging APIs `llama_set_embeddings_nextn()` and `llama_get_embeddings_nextn_ith()` to inject next-n hidden states.
* **DFLASH / DSpark:** Configured via model loaders such as `llama_model_dflash::load_arch_hparams()` [src/models/dflash.cpp:7-85]() and `llama_model_dflash::load_arch_tensors()` [src/models/dflash.cpp:87-126](), which parse block sizes, conv kernels, and target layers from GGUF metadata.

Sources: [src/models/dflash.cpp:7-126]()

---

## N-gram Cache and Map Variants

N-gram-based speculation relies on local substring recurrence without requiring a neural draft model. The speculator includes specialized modules for cache tracking and trie-based mapping:
* `ngram-cache.h` / `ngram-cache.cpp`
* `ngram-map.h` / `ngram-map.cpp`
* `ngram-mod.h`

These components record recent token windows to predict succeeding tokens based on historical prefix frequencies [common/speculative.cpp:8-10]().

Sources: [common/speculative.cpp:8-10](), [common/ngram-map.cpp:49-112]()

---

## Checkpointing and Per-Sequence State

To support backtracking when draft tokens are rejected by the target model, speculative implementations use context checkpoints (`common_prompt_checkpoint`) [examples/speculative-simple/speculative-simple.cpp:161-184](). The target context state can be rolled back to the position prior to draft evaluation, and per-sequence state can be queried or restored using `common_speculative_get_state()` and `common_speculative_set_state()` [common/speculative.h:98-100]().

Sources: [common/speculative.h:98-100](), [examples/speculative-simple/speculative-simple.cpp:156-200]()

---

# Page: Multi-GPU and Distributed Inference

# Multi-GPU and Distributed Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-backend.h](ggml/include/ggml-backend.h)
- [ggml/include/ggml-rpc.h](ggml/include/ggml-rpc.h)
- [ggml/src/ggml-backend-impl.h](ggml/src/ggml-backend-impl.h)
- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [ggml/src/ggml-rpc/CMakeLists.txt](ggml/src/ggml-rpc/CMakeLists.txt)
- [ggml/src/ggml-rpc/ggml-rpc.cpp](ggml/src/ggml-rpc/ggml-rpc.cpp)
- [ggml/src/ggml-rpc/log.cpp](ggml/src/ggml-rpc/log.cpp)
- [ggml/src/ggml-rpc/log.h](ggml/src/ggml-rpc/log.h)
- [ggml/src/ggml-rpc/transport-apple.cpp](ggml/src/ggml-rpc/transport-apple.cpp)
- [ggml/src/ggml-rpc/transport-apple.h](ggml/src/ggml-rpc/transport-apple.h)
- [ggml/src/ggml-rpc/transport.cpp](ggml/src/ggml-rpc/transport.cpp)
- [ggml/src/ggml-rpc/transport.h](ggml/src/ggml-rpc/transport.h)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/rpc/README.md](tools/rpc/README.md)
- [tools/rpc/rpc-server.cpp](tools/rpc/rpc-server.cpp)

</details>



## Purpose and Scope

This page describes multi-device and distributed inference mechanisms in `llama.cpp` and `GGML`: device aggregation via the `GGML` meta backend, remote-device execution through the RPC backend (`ggml-rpc`), multi-buffer allocation across multiple devices, and **Mixture-of-Experts (MoE) expert caching** for managing host-resident experts on device memory during distributed or multi-GPU execution. [ggml/src/ggml-backend-meta.cpp:54-83](), [ggml/include/ggml-rpc.h:19-31](), [src/llama-moe-cache.h:33-40]()

Sources: [ggml/src/ggml-backend-meta.cpp:54-83](), [ggml/include/ggml-rpc.h:19-31](), [src/llama-moe-cache.h:33-40]()

---

## Overview of Multi-Device Strategies

The runtime can distribute model weights, KV caches, and computations across local accelerators and remote nodes. The GGML meta backend aggregates multiple simple backend devices into a composite device (`ggml_backend_meta_device_context`). Its context stores member devices (`simple_devs`) and a split-state callback (`get_split_state`), reporting the sum of member memory and verifying that every member supports scheduled operations. [ggml/src/ggml-backend-meta.cpp:54-83](), [ggml/src/ggml-backend-meta.cpp:99-110](), [ggml/src/ggml-backend-meta.cpp:154-159]()

For distributed execution across network boundaries, the RPC backend offloads operations to remote `ggml-rpc-server` instances.

### Multi-Device Inference Architecture (Code Entity Space)

Title: Multi-Device Inference Architecture

```mermaid
flowchart LR
    llama_cli["llama-cli"]
    rpc_backend["ggml_backend_rpc_init"]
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

The diagram connects user-facing RPC configuration to the RPC backend API (`ggml_backend_rpc_init`) and server (`ggml-rpc-server`), then shows the meta-device context's device collection (`simple_devs`) and split-state callback (`get_split_state`). [tools/rpc/README.md:74-84](), [ggml/include/ggml-rpc.h:20-31](), [tools/rpc/rpc-server.cpp:170-182](), [ggml/src/ggml-backend-meta.cpp:54-64]()

Sources: [tools/rpc/README.md:74-84](), [ggml/include/ggml-rpc.h:20-31](), [tools/rpc/rpc-server.cpp:170-182](), [ggml/src/ggml-backend-meta.cpp:54-64]()

---

## MoE Expert Caching (`llama_moe_cache`)

For Mixture-of-Experts (MoE) models where expert weights exceed device VRAM capacity or reside on host memory, `llama.cpp` utilizes `llama_moe_cache` to keep recently and repeatedly used experts cached in device buffers. Each layer maintains a slot map in host memory, uploaded via copy callbacks when scheduled. [src/llama-moe-cache.h:33-40]()

`llama_moe_cache` uses a combined recency and frequency (CRF) LRU eviction policy per frequency class across expert groups, tracking token clocks and dynamic misses. [src/llama-moe-cache.cpp:21-48]()

### MoE Cache Architecture (Code Entity Space)

Title: MoE Cache Architecture

```mermaid
flowchart TD
    model["llama_model"]
    moe_cache["llama_moe_cache"]
    impl["llama_moe_cache::impl"]
    lru["moe_cache_lru"]
    build_lookup["build_lookup"]
    build_experts["build_experts"]
    copy["copy"]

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

## RPC Backend for Distributed Execution

The RPC backend (`ggml-rpc`) exposes GGML devices on remote hosts and lets a client communicate with one or more `ggml-rpc-server` instances to offload computation. Its public interface includes backend initialization (`ggml_backend_rpc_init`), RPC buffer-type lookup (`ggml_backend_rpc_buffer_type`), remote-device memory lookup (`ggml_backend_rpc_get_device_memory`), server startup (`ggml_backend_rpc_start_server`), registry access (`ggml_backend_rpc_reg`), and server registration (`ggml_backend_rpc_add_server`). [tools/rpc/README.md:7-9](), [ggml/include/ggml-rpc.h:19-31]()

The RPC implementation defines a packed `rpc_tensor` structure containing tensor identity, type, buffer reference, dimensions (`ne`), strides (`nb`), operation metadata (`op`, `op_params`), source references (`src`), view information (`view_src`, `view_offs`), data reference (`data`), name, and use count. The protocol command enumeration (`rpc_cmd`) includes buffer allocation, alignment checks, buffer base retrieval, tensor get/set operations, graph computes (`RPC_CMD_GRAPH_COMPUTE`), and communication helpers (`RPC_CMD_COMM_INIT`, `RPC_CMD_COMM_ALLREDUCE`). [ggml/src/ggml-rpc/ggml-rpc.cpp:33-83]()

### RPC Client-Server Architecture (Code Entity Space)

Title: RPC Client-Server Architecture

```mermaid
flowchart LR
    inference["llama-cli or llama-server"]
    rpc_option["--rpc host:port"]
    rpc_api["ggml_backend_rpc_init"]
    socket["socket_t::impl"]
    hello["RPC_CMD_HELLO"]
    command["RPC_CMD_GRAPH_COMPUTE"]
    rpc_server["ggml-rpc-server"]
    server_api["ggml_backend_rpc_start_server"]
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

The public API names the client initialization and server-start interfaces. The transport abstraction provides socket creation, data transfer, capability exchange via `rpc_msg_hello_req` / `rpc_msg_hello_rsp`, and transport identification. [ggml/include/ggml-rpc.h:19-31](), [ggml/src/ggml-rpc/transport.h:39](), [ggml/src/ggml-rpc/ggml-rpc.cpp:56-83](), [tools/rpc/README.md:98-107]()

Sources: [ggml/include/ggml-rpc.h:19-31](), [ggml/src/ggml-rpc/transport.h:39](), [ggml/src/ggml-rpc/ggml-rpc.cpp:56-83](), [tools/rpc/README.md:98-107]()

---

## Multi-Device Allocation and Buffer Planning

GGML handles multi-device buffer allocation via `ggml_backend_buft_alloc_buffer_n()` and planner routines (`ggml_backend_buft_alloc_buffer_n_plan`) [ggml/src/ggml-backend.cpp:48-89](). Tensors are evaluated against buffer alignment and maximum size limits, splitting across multiple buffers if required (`ggml_backend_buft_alloc_buffer_n_default`) [ggml/src/ggml-backend.cpp:91-158]().

Sources: [ggml/src/ggml-backend.cpp:48-158]()

---

## Summary

Multi-GPU and distributed inference in `llama.cpp` is achieved through device aggregation (`ggml_backend_meta`), remote execution (`ggml-rpc` with TCP/RDMA transports), tensor splitting options (`--tensor-split`), and memory-efficient MoE expert caching (`llama_moe_cache`) for host-resident experts. [ggml/src/ggml-backend-meta.cpp:54-83](), [ggml/include/ggml-rpc.h:19-31](), [src/llama-moe-cache.h:33-40](), [tools/rpc/README.md:74-84]()

Sources: [ggml/src/ggml-backend-meta.cpp:54-83](), [ggml/include/ggml-rpc.h:19-31](), [src/llama-moe-cache.h:33-40](), [tools/rpc/README.md:74-84]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/settings.json](.gemini/settings.json)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [skills/code-review/SKILL.md](skills/code-review/SKILL.md)
- [tests/test-export-graph-ops.cpp](tests/test-export-graph-ops.cpp)
- [tests/test-rpc-multi-server.cpp](tests/test-rpc-multi-server.cpp)
- [tests/test-rpc-multi-server.sh](tests/test-rpc-multi-server.sh)
- [tests/test-rpc-unreachable.cpp](tests/test-rpc-unreachable.cpp)
- [tools/rpc/CMakeLists.txt](tools/rpc/CMakeLists.txt)

</details>



## Purpose and scope

This page is a high-level guide to developing and contributing to `llama.cpp`. It connects the build, test, CI/CD, and upstream GGML synchronization topics; use the child pages for implementation details. For user-facing build instructions, see [Installation and Building](#2.1).

Sources: [README.md:103]()

---

## Overview

Contributions span the core library, GGML and its backends, tools, tests, and conversion code. `CODEOWNERS` maps many of these areas to reviewers and collaborators, while `CONTRIBUTING.md` and `README.md` set expectations for proposing, testing, and maintaining changes. Changes should be focused and supportable across the project’s platforms and backends [README.md:103]().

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

Sources: [README.md:103]()

---

## Development Environment and Guidelines

### AI usage policy and agent guidelines

AI-assisted code is permitted under strict conditions, but contributors are responsible for understanding, reviewing, and defending every submitted change. Meaningful AI assistance must be disclosed according to the contribution guidance in `CONTRIBUTING.md` and related agent rules. The project emphasizes human understanding and long-term ownership of changes [README.md:103]().

### Coding standards and pull requests

Before starting, search for related issues and pull requests. Feature proposals should begin with discussion in an issue; bug-fix pull requests should include a reproducible issue and regression test. Keep changes focused, consider cross-platform compatibility, and avoid unnecessary dependencies [README.md:103]().

Sources: [README.md:103]()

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

Testing is part of the contribution workflow: bug fixes need regression tests, and GGML operator changes should include corresponding backend tests. Contributors are also asked to check perplexity and performance when relevant and to run the full CI locally where possible. For test organization and local execution guidance, see [Testing Infrastructure](#9.2). [README.md:103]()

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

Sources: [README.md:74-75,103]()

### Pull request expectations

Separate unrelated changes into focused pull requests. Check for existing work first; include tests for bug fixes, and provide relevant quality or performance evidence when changes may affect inference. Maintainers wait for CI results before merging and may decline changes that do not fit the project’s architecture or maintenance capacity [README.md:103]().

Sources: [README.md:103]()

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

- [.ecrc](.ecrc)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [app/CMakeLists.txt](app/CMakeLists.txt)
- [app/llama.cpp](app/llama.cpp)
- [common/CMakeLists.txt](common/CMakeLists.txt)
- [common/build-info.cpp.in](common/build-info.cpp.in)
- [common/build-info.h](common/build-info.h)
- [docs/build.md](docs/build.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/test-cmake/.gitignore](examples/test-cmake/.gitignore)
- [examples/test-cmake/CMakeLists.txt](examples/test-cmake/CMakeLists.txt)
- [examples/test-cmake/README.md](examples/test-cmake/README.md)
- [examples/test-cmake/build.sh](examples/test-cmake/build.sh)
- [examples/test-cmake/test-cmake.cpp](examples/test-cmake/test-cmake.cpp)
- [ggml/CMakeLists.txt](ggml/CMakeLists.txt)
- [ggml/src/CMakeLists.txt](ggml/src/CMakeLists.txt)
- [ggml/src/ggml-backend-reg.cpp](ggml/src/ggml-backend-reg.cpp)
- [ggml/src/ggml-cuda/CMakeLists.txt](ggml/src/ggml-cuda/CMakeLists.txt)
- [ggml/src/ggml-hip/CMakeLists.txt](ggml/src/ggml-hip/CMakeLists.txt)
- [ggml/src/ggml-musa/CMakeLists.txt](ggml/src/ggml-musa/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [tools/server/CMakeLists.txt](tools/server/CMakeLists.txt)
- [tools/tuning/CMakeLists.txt](tools/tuning/CMakeLists.txt)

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

- [ci/run.sh](ci/run.sh)
- [common/reasoning-budget.cpp](common/reasoning-budget.cpp)
- [common/reasoning-budget.h](common/reasoning-budget.h)
- [common/sampling.cpp](common/sampling.cpp)
- [common/sampling.h](common/sampling.h)
- [examples/batched.swift/Sources/main.swift](examples/batched.swift/Sources/main.swift)
- [examples/llama.swiftui/llama.cpp.swift/LibLlama.swift](examples/llama.swiftui/llama.cpp.swift/LibLlama.swift)
- [src/llama-memory.cpp](src/llama-memory.cpp)
- [src/llama-sampler.cpp](src/llama-sampler.cpp)
- [src/llama-sampler.h](src/llama-sampler.h)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/llama-context/cases-kv.cpp](tests/llama-context/cases-kv.cpp)
- [tests/llama-context/cases-rs.cpp](tests/llama-context/cases-rs.cpp)
- [tests/llama-context/test-runner.cpp](tests/llama-context/test-runner.cpp)
- [tests/llama-context/test-util.cpp](tests/llama-context/test-util.cpp)
- [tests/test-backend-sampler.cpp](tests/test-backend-sampler.cpp)
- [tests/test-batch-alloc.cpp](tests/test-batch-alloc.cpp)
- [tests/test-reasoning-budget.cpp](tests/test-reasoning-budget.cpp)
- [tests/test-sampling.cpp](tests/test-sampling.cpp)
- [tools/server/server-chat.cpp](tools/server/server-chat.cpp)
- [tools/server/server-chat.h](tools/server/server-chat.h)
- [tools/server/server-realtime.cpp](tools/server/server-realtime.cpp)
- [tools/server/server-realtime.h](tools/server/server-realtime.h)
- [tools/server/tests/unit/test_basic.py](tools/server/tests/unit/test_basic.py)
- [tools/server/tests/unit/test_chat_completion.py](tools/server/tests/unit/test_chat_completion.py)
- [tools/server/tests/unit/test_compat_anthropic.py](tools/server/tests/unit/test_compat_anthropic.py)
- [tools/server/tests/unit/test_completion.py](tools/server/tests/unit/test_completion.py)
- [tools/server/tests/unit/test_lora.py](tools/server/tests/unit/test_lora.py)
- [tools/server/tests/unit/test_slot_save.py](tools/server/tests/unit/test_slot_save.py)
- [tools/server/tests/unit/test_template.py](tools/server/tests/unit/test_template.py)
- [tools/server/tests/unit/test_tool_call.py](tools/server/tests/unit/test_tool_call.py)
- [tools/server/tests/unit/test_vision_api.py](tools/server/tests/unit/test_vision_api.py)

</details>



## Purpose and Scope

This page describes the testing infrastructure across the `llama.cpp` codebase, including CMake/CTest build helpers, C++ component and sampler tests (`tests/test-sampling.cpp`, `src/llama-sampler.cpp`), KV cache configuration tests, Jinja template engine tests, pytest-based server integration tests (`tools/server/tests/unit/`), and platform-specific backend validation suites. [tests/CMakeLists.txt:1-163](), [tests/test-sampling.cpp:1-100](), [tools/server/tests/unit/test_completion.py:1-40]()

Sources: [tests/CMakeLists.txt:1-163](), [tests/test-sampling.cpp:1-100](), [tools/server/tests/unit/test_completion.py:1-40]()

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
        KV_Cache["KV cache layer and type constraints"]
        TemplateValidation["Jinja runtime template rendering"]
        ServerAPIValidation["HTTP server endpoint behavior"]
        SamplingTests["Sampler distribution and penalties"]
    end

    subgraph "Code_Entity_Space"
        TokenizerTarget["tests/CMakeLists.txt: test-tokenizer-0"]
        KVTest["tests/test-kv-cache.cpp: main"]
        JinjaMain["tests/test-jinja.cpp: main"]
        ServerComp["tools/server/tests/unit/test_completion.py"]
        ServerChat["tools/server/tests/unit/test_chat_completion.py"]
        SamplerTest["tests/test-sampling.cpp: sampler_tester"]
    end

    TokenizerValidation --> TokenizerTarget
    KV_Cache --> KVTest
    TemplateValidation --> JinjaMain
    ServerAPIValidation --> ServerComp
    ServerAPIValidation --> ServerChat
    SamplingTests --> SamplerTest
```

Sources: [tests/CMakeLists.txt:137-163](), [tests/test-sampling.cpp:24-63](), [tools/server/tests/unit/test_completion.py:20-43](), [tools/server/tests/unit/test_chat_completion.py:13-53]()

---

## Core C++ Test Suites and Implementation Details

### Sampler Testing (`test-sampling.cpp`)
`tests/test-sampling.cpp` validates individual sampling algorithms (temperature scaling, top-k, top-p, min-p, XTC, typical sampling, repetition/frequency/presence penalties, and DRY penalties) using `sampler_tester` structures that assert expected probability distributions against configured `llama_sampler` instances. [tests/test-sampling.cpp:24-200]()

Sources: [tests/test-sampling.cpp:24-200](), [src/llama-sampler.cpp:1-216]()

### Jinja Runtime Tests (`test-jinja.cpp`)
`tests/test-jinja.cpp` exercises the built-in Jinja template engine (`common/jinja/`) covering whitespace control, conditionals, loops, filters, macros, and string methods. It instantiates a `testing` runner in `main` to execute named test cases [tests/test-jinja.cpp:47-90]().

**Diagram: Jinja test execution flow**

```mermaid
flowchart TD
    subgraph "Natural_Language_Space"
        JinjaTemplateRender["Jinja Template Rendering"]
    end

    subgraph "Code_Entity_Space"
        Main["tests/test-jinja.cpp: main"]
        Filter["testing::set_filter"]
        TestDispatch["testing::test"]
        TemplateTest["test_template"]
        RuntimeExec["jinja/runtime.cpp execution"]
        Assertion["Assertion against expected output"]
    end

    JinjaTemplateRender --> Main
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
- `test_completion.py`: Verifies `/completion` non-streaming, streaming, connection reuse, and OpenAI client compatibility [tools/server/tests/unit/test_completion.py:20-148]().
- `test_chat_completion.py`: Validates `/chat/completions` handling, multi-turn contexts, token caching details, streaming chunks, and Jinja templates [tools/server/tests/unit/test_chat_completion.py:13-154]().
- `test_vision_api.py`: Tests multimodal capability discovery, vision completion, and image embeddings [tools/server/tests/unit/test_vision_api.py:46-171]().
- `test_compat_anthropic.py`: Validates Anthropic-compatible `/v1/messages` endpoints, streaming events, and system prompts [tools/server/tests/unit/test_compat_anthropic.py:42-183]().

To run server integration tests locally:
```shell
cd tools/server/tests
pip install -r requirements.txt
./tests.sh
```
Optional environment variables such as `PORT`, `LLAMA_SERVER_BIN_PATH`, `DEBUG`, `N_GPU_LAYERS`, and `SLOW_TESTS=1` configure test behavior [tools/server/tests/README.md:26-40]().

Sources: [tools/server/tests/unit/test_completion.py:1-178](), [tools/server/tests/unit/test_chat_completion.py:1-154](), [tools/server/tests/unit/test_vision_api.py:1-171](), [tools/server/tests/unit/test_compat_anthropic.py:1-183]()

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

- [.devops/cann.Dockerfile](.devops/cann.Dockerfile)
- [.devops/cpu.Dockerfile](.devops/cpu.Dockerfile)
- [.devops/cuda.Dockerfile](.devops/cuda.Dockerfile)
- [.devops/intel.Dockerfile](.devops/intel.Dockerfile)
- [.devops/musa.Dockerfile](.devops/musa.Dockerfile)
- [.devops/openvino.Dockerfile](.devops/openvino.Dockerfile)
- [.devops/rocm.Dockerfile](.devops/rocm.Dockerfile)
- [.devops/s390x.Dockerfile](.devops/s390x.Dockerfile)
- [.devops/vulkan.Dockerfile](.devops/vulkan.Dockerfile)
- [.devops/zendnn.Dockerfile](.devops/zendnn.Dockerfile)
- [.dockerignore](.dockerignore)
- [.github/ISSUE_TEMPLATE/010-bug-compilation.yml](.github/ISSUE_TEMPLATE/010-bug-compilation.yml)
- [.github/ISSUE_TEMPLATE/011-bug-results.yml](.github/ISSUE_TEMPLATE/011-bug-results.yml)
- [.github/ISSUE_TEMPLATE/019-bug-misc.yml](.github/ISSUE_TEMPLATE/019-bug-misc.yml)
- [.github/ISSUE_TEMPLATE/020-enhancement.yml](.github/ISSUE_TEMPLATE/020-enhancement.yml)
- [.github/ISSUE_TEMPLATE/030-research.yml](.github/ISSUE_TEMPLATE/030-research.yml)
- [.github/ISSUE_TEMPLATE/040-refactor.yml](.github/ISSUE_TEMPLATE/040-refactor.yml)
- [.github/actions/ccache-buckets/action.yml](.github/actions/ccache-buckets/action.yml)
- [.github/actions/get-tag-name/action.yml](.github/actions/get-tag-name/action.yml)
- [.github/actions/windows-setup-cuda/action.yml](.github/actions/windows-setup-cuda/action.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/build-android.yml](.github/workflows/build-android.yml)
- [.github/workflows/build-apple.yml](.github/workflows/build-apple.yml)
- [.github/workflows/build-cache.yml](.github/workflows/build-cache.yml)
- [.github/workflows/build-cpu.yml](.github/workflows/build-cpu.yml)
- [.github/workflows/build-cuda-ubuntu.yml](.github/workflows/build-cuda-ubuntu.yml)
- [.github/workflows/build-cuda-windows.yml](.github/workflows/build-cuda-windows.yml)
- [.github/workflows/build-ibm.yml](.github/workflows/build-ibm.yml)
- [.github/workflows/build-msys.yml](.github/workflows/build-msys.yml)
- [.github/workflows/build-opencl.yml](.github/workflows/build-opencl.yml)
- [.github/workflows/build-openvino.yml](.github/workflows/build-openvino.yml)
- [.github/workflows/build-riscv.yml](.github/workflows/build-riscv.yml)
- [.github/workflows/build-sanitize.yml](.github/workflows/build-sanitize.yml)
- [.github/workflows/build-sycl.yml](.github/workflows/build-sycl.yml)
- [.github/workflows/build-vulkan.yml](.github/workflows/build-vulkan.yml)
- [.github/workflows/build-wasm.yml](.github/workflows/build-wasm.yml)
- [.github/workflows/build-webgpu.yml](.github/workflows/build-webgpu.yml)
- [.github/workflows/check-vendor.yml](.github/workflows/check-vendor.yml)
- [.github/workflows/close-issue.yml](.github/workflows/close-issue.yml)
- [.github/workflows/code-style.yml](.github/workflows/code-style.yml)
- [.github/workflows/copilot-setup-steps.yml](.github/workflows/copilot-setup-steps.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/editorconfig.yml](.github/workflows/editorconfig.yml)
- [.github/workflows/gguf-publish.yml](.github/workflows/gguf-publish.yml)
- [.github/workflows/hip-quality-check.yml](.github/workflows/hip-quality-check.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/make-release.yml](.github/workflows/make-release.yml)
- [.github/workflows/pre-tokenizer-hashes.yml](.github/workflows/pre-tokenizer-hashes.yml)
- [.github/workflows/python-check-requirements.yml](.github/workflows/python-check-requirements.yml)
- [.github/workflows/python-lint.yml](.github/workflows/python-lint.yml)
- [.github/workflows/python-type-check.yml](.github/workflows/python-type-check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/server-speculative.yml](.github/workflows/server-speculative.yml)
- [.github/workflows/server.yml](.github/workflows/server.yml)
- [.github/workflows/update-ops-docs.yml](.github/workflows/update-ops-docs.yml)
- [.github/workflows/winget.yml](.github/workflows/winget.yml)
- [build-xcframework.sh](build-xcframework.sh)
- [ci/README-MUSA.md](ci/README-MUSA.md)
- [ci/README.md](ci/README.md)
- [cmake/common.cmake](cmake/common.cmake)
- [cmake/download-models.cmake](cmake/download-models.cmake)
- [conversion/bert.py](conversion/bert.py)
- [conversion/minimax.py](conversion/minimax.py)
- [conversion/muse_glimmer.py](conversion/muse_glimmer.py)
- [conversion/muse_spark.py](conversion/muse_spark.py)
- [docs/docker.md](docs/docker.md)
- [docs/release.md](docs/release.md)
- [examples/eval-callback/CMakeLists.txt](examples/eval-callback/CMakeLists.txt)
- [ggml/cmake/common.cmake](ggml/cmake/common.cmake)
- [ggml/include/ggml-zdnn.h](ggml/include/ggml-zdnn.h)
- [ggml/src/ggml-cuda/gated-delta-net-mma.cu](ggml/src/ggml-cuda/gated-delta-net-mma.cu)
- [ggml/src/ggml-zdnn/.gitignore](ggml/src/ggml-zdnn/.gitignore)
- [scripts/check-apiabi-compat.sh](scripts/check-apiabi-compat.sh)
- [scripts/check-release-apiabi.sh](scripts/check-release-apiabi.sh)
- [scripts/hip/gcn-cdna-vgpr-check.py](scripts/hip/gcn-cdna-vgpr-check.py)
- [scripts/jinja/jinja-tester.py](scripts/jinja/jinja-tester.py)
- [scripts/jinja/requirements.txt](scripts/jinja/requirements.txt)
- [scripts/make-release-checks.sh](scripts/make-release-checks.sh)
- [scripts/make-release-desc.sh](scripts/make-release-desc.sh)
- [scripts/make-release-summary.txt](scripts/make-release-summary.txt)
- [scripts/tool_bench.py](scripts/tool_bench.py)
- [scripts/ui-assets.cmake](scripts/ui-assets.cmake)
- [tests/test-quantize-be.sh](tests/test-quantize-be.sh)
- [tools/server/tests/README.md](tools/server/tests/README.md)
- [tools/server/tests/pytest.ini](tools/server/tests/pytest.ini)
- [tools/server/tests/unit/test_spec_methods.py](tools/server/tests/unit/test_spec_methods.py)
- [ui/apps/chat/sources.cmake](ui/apps/chat/sources.cmake)
- [vendor/stb/CMakeLists.txt](vendor/stb/CMakeLists.txt)

</details>



## Purpose and Scope

This page documents the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for `llama.cpp`. This includes GitHub Actions workflows orchestrating cross-platform compilation, hardware-accelerated backend testing (CPU, Vulkan, SYCL, WebGPU, Snapdragon), caching strategies (`ccache` and Hugging Face buckets), containerized multi-stage Docker builds via `.devops/`, release automation, and Nix package derivations.

Sources: [.github/workflows/release.yml:1-44](), [.github/workflows/docker.yml:1-35](), [.github/workflows/build-cpu.yml:1-38](), [.devops/cpu.Dockerfile:1-50]()

## Overview

The CI/CD pipelines use event triggers (such as `push`, `pull_request`, `workflow_dispatch`, and scheduled cron jobs) along with path filters to optimize resource consumption. Workflows are partitioned by targeted hardware backends, ensuring modular and isolated test execution.

Sources: [.github/workflows/release.yml:3-28](), [.github/workflows/docker.yml:12-26](), [.github/workflows/build-cpu.yml:3-30]()

### Workflow Responsibilities

| Workflow File | Target Accelerator / Scope | Key Responsibility |
|---|---|---|
| `release.yml` | Multi-Platform (macOS, Ubuntu) | Validates release eligibility, manages tags, and builds official release binary archives. [[.github/workflows/release.yml:45-120]]() |
| `docker.yml` | Multi-Platform / Docker Hub & GHCR | Builds and pushes multi-arch Docker images (`full`, `light`, `server`) across CPU and GPU variants. [[.github/workflows/docker.yml:83-116]]() |
| `build-cpu.yml` | CPU / OpenBLAS / RPC | Validates core CPU execution paths across Ubuntu and Windows (`x64`, `arm64`, static, OpenBLAS). [[.github/workflows/build-cpu.yml:47-158]]() |
| `server.yml` | Server & HTTP Integration | Validates `llama-server` endpoints using extensive Python integration test suites on Ubuntu and Windows. [[.github/workflows/server.yml:1-60]]() |
| `make-release.yml` | Release Management | Handles dry-run validation, API/ABI compatibility checks (`abi-compliance-checker`), release tags, and asset distribution. [[.github/workflows/make-release.yml:1-40]]() |

Sources: [.github/workflows/release.yml:45-120](), [.github/workflows/docker.yml:83-116](), [.github/workflows/build-cpu.yml:47-158](), [.github/workflows/server.yml:1-60](), [.github/workflows/make-release.yml:1-40]()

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
Sources: [.github/workflows/build-cpu.yml:47-121](), [.github/workflows/server.yml:61-119]()

### Accelerator-Specific Configuration
- **CUDA (`.devops/cuda.Dockerfile`)**: Multi-stage builds compiling with CUDA toolkit versions (e.g. 12.8.1, 13.5.0) and targeting specific compute architectures. [[.github/workflows/docker.yml:105-108]]()
- **Intel SYCL (`.devops/intel.Dockerfile`)**: Sources Intel oneAPI toolchains, installs oneDNN components and Level Zero, and builds with `icx`/`icpx`. [[.devops/intel.Dockerfile:26-58]]()
- **ROCm (`.devops/rocm.Dockerfile`)**: Targets AMD ROCm environments with `AMDGPU_TARGETS` configured for a wide array of GFX architectures (e.g., `gfx908`, `gfx942`, `gfx1100`, `gfx1200`). [[.devops/rocm.Dockerfile:41-67]]()
- **Vulkan (`.devops/vulkan.Dockerfile`)**: Configures CMake with `-DGGML_VULKAN=ON`, leveraging `glslc` and `spirv-headers`. [[.devops/vulkan.Dockerfile:30-41]]()

Sources: [.github/workflows/docker.yml:105-114](), [.devops/intel.Dockerfile:26-58](), [.devops/rocm.Dockerfile:41-67](), [.devops/vulkan.Dockerfile:30-41]()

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
Sources: [.devops/intel.Dockerfile:10-170](), [.devops/vulkan.Dockerfile:8-126]()

### Container Image Variants
- `web`: Uses Node.js to compile the SvelteKit UI located in `ui/apps/chat/` [[.devops/intel.Dockerfile:10-25]](), [[.devops/vulkan.Dockerfile:8-23]]().
- `build`: Compiles `llama.cpp` binaries and dynamic libraries with backend flags (`-DGGML_BACKEND_DL=ON`) [[.devops/intel.Dockerfile:26-58]](), [[.devops/vulkan.Dockerfile:24-41]]().
- `full`: Contains all runtime tools, python conversion scripts, requirements, and `tools.sh` [[.devops/intel.Dockerfile:124-149]](), [[.devops/vulkan.Dockerfile:83-103]]().
- `light`: Strips down to core executables like `llama-cli` and `llama-completion` [[.devops/intel.Dockerfile:151-160]](), [[.devops/vulkan.Dockerfile:105-112]]().
- `server`: Exposes an optimized container running `llama-server` on port `8080` with a built-in health check [[.devops/intel.Dockerfile:162-171]](), [[.devops/vulkan.Dockerfile:114-127]]().

Sources: [.devops/intel.Dockerfile:10-171](), [.devops/vulkan.Dockerfile:8-126]()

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
    "ReleaseValidation" -->|runs| "make-release.yml"
```
Sources: [.github/workflows/release.yml:45-120](), [.github/workflows/make-release.yml:41-84]()

**Diagram: Accelerator and Server CI Pipeline Mapping**
```mermaid
flowchart TD
    "ServerCI" -->|configures| "server.yml"
    "DockerMatrix" -->|configures| "docker.yml"
    "IntelDockerBuild" -->|invokes| "intel.Dockerfile"
    "VulkanDockerBuild" -->|invokes| "vulkan.Dockerfile"
    "ServerIntegrationTests" -->|executes| "tools/server/tests/tests.sh"
```
Sources: [.github/workflows/server.yml:61-146](), [.github/workflows/docker.yml:83-116](), [.devops/intel.Dockerfile:1-58](), [.devops/vulkan.Dockerfile:24-41]()

Sources: [.github/workflows/release.yml:45-120](), [.github/workflows/make-release.yml:41-84](), [.github/workflows/server.yml:61-146](), [.github/workflows/docker.yml:83-116](), [.devops/intel.Dockerfile:1-58](), [.devops/vulkan.Dockerfile:24-41]()

---

# Page: GGML Synchronization and Contributing

# GGML Synchronization and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/settings.json](.gemini/settings.json)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [AUTHORS](AUTHORS)
- [CLAUDE.md](CLAUDE.md)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [ggml/cmake/GitVars.cmake](ggml/cmake/GitVars.cmake)
- [scripts/gen-authors.sh](scripts/gen-authors.sh)
- [scripts/sync-ggml-am.sh](scripts/sync-ggml-am.sh)
- [scripts/sync-ggml.last](scripts/sync-ggml.last)
- [scripts/sync-ggml.sh](scripts/sync-ggml.sh)
- [scripts/sync_vendor.py](scripts/sync_vendor.py)
- [skills/code-review/SKILL.md](skills/code-review/SKILL.md)
- [tests/test-export-graph-ops.cpp](tests/test-export-graph-ops.cpp)
- [tests/test-rpc-multi-server.cpp](tests/test-rpc-multi-server.cpp)
- [tests/test-rpc-multi-server.sh](tests/test-rpc-multi-server.sh)
- [tests/test-rpc-unreachable.cpp](tests/test-rpc-unreachable.cpp)
- [tools/rpc/CMakeLists.txt](tools/rpc/CMakeLists.txt)
- [vendor/cpp-httplib/CMakeLists.txt](vendor/cpp-httplib/CMakeLists.txt)
- [vendor/cpp-httplib/httplib.cpp](vendor/cpp-httplib/httplib.cpp)
- [vendor/cpp-httplib/httplib.h](vendor/cpp-httplib/httplib.h)
- [vendor/miniaudio/miniaudio.h](vendor/miniaudio/miniaudio.h)
- [vendor/sheredom/subprocess.h](vendor/sheredom/subprocess.h)
- [vendor/stb/stb_image.h](vendor/stb/stb_image.h)

</details>



## Purpose and Scope

This page documents the mechanisms used by `llama.cpp` to synchronize its vendored GGML tree and third-party dependencies, alongside the contribution guidelines, review governance mappings, coding standards, AI usage policies, and quality assurance setups defined across the repository [scripts/sync-ggml-am.sh:1-158](), [scripts/sync-ggml.sh:1-20](), [scripts/sync_vendor.py:1-151](), [CONTRIBUTING.md:1-91](), [AGENTS.md:1-110](), [skills/code-review/SKILL.md:1-64]().

Sources: [scripts/sync-ggml-am.sh:1-158](), [scripts/sync-ggml.sh:1-20](), [scripts/sync_vendor.py:1-151](), [CONTRIBUTING.md:1-91](), [AGENTS.md:1-110](), [skills/code-review/SKILL.md:1-64]()

---

## GGML Repository Relationship and Synchronization Architecture

The synchronization pipeline between the standalone GGML repository and `llama.cpp` relies on two distinct scripts. `scripts/sync-ggml-am.sh` acts as the primary patch-based ingestion tool, reading the baseline hash from `scripts/sync-ggml.last`, discovering upstream commits, filtering out merge or PR references, formatting patches, rewriting paths to fit the `ggml/` subdirectory layout, applying them via `git am`, and updating the synchronization marker [scripts/sync-ggml.sh:3-20](), [scripts/sync-ggml-am.sh:24-25](), [scripts/sync-ggml-am.sh:46-54](), [scripts/sync-ggml-am.sh:61-87](), [scripts/sync-ggml-am.sh:147-154]().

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

`scripts/sync_vendor.py` manages third-party software components by downloading pinned versions or repository releases, applying local text replacements, and processing header splits [scripts/sync_vendor.py:8-50]().

| Dependency | Version / Commit Pin | Destination Path |
|---|---|---|
| `nlohmann/json` | Version `v3.12.0` | `vendor/nlohmann/json.hpp`, `json_fwd.hpp` [scripts/sync_vendor.py:8-22]() |
| `stb` | Commit `9f755b6` (`stb_image` v2.32) | `vendor/stb/stb_image.h` [scripts/sync_vendor.py:11-24]() |
| `miniaudio` | Pinned commit `877ea4a` | `vendor/miniaudio/miniaudio.h` [scripts/sync_vendor.py:27-28]() |
| `cpp-httplib` | Tag `refs/tags/v0.67.0` | `vendor/cpp-httplib/` (via `split.py`) [scripts/sync_vendor.py:8-32]() |
| `xxHash`, `sha1`, `sha256`, `rotate-bits` | Pinned commit hashes | `vendor/hash/` [scripts/sync_vendor.py:14-49]() |

The script executes exact string replacement `patches` (such as namespace wrapping for `sha1.h`/`sha1.c` and fixing C11 `stdalign` checks in xxHash) and applies git patch files like `vendor/nlohmann/json-deep-nesting.patch` [scripts/sync_vendor.py:53-113]().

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
Sources: [scripts/sync_vendor.py:8-50](), [scripts/sync_vendor.py:53-113](), [scripts/sync_vendor.py:115-151]()

Sources: [scripts/sync_vendor.py:8-50](), [scripts/sync_vendor.py:53-113](), [scripts/sync_vendor.py:115-151]()

---

## Contribution Workflow, Governance, and AI Policy

### Contributor Roles and Tiers

- **Contributors**: Individuals who submit code contributions without administrative privileges [CONTRIBUTING.md:3-8]().
- **Collaborators (Triage)**: Trusted contributors responsible for maintaining and reviewing specific repository modules [CONTRIBUTING.md:3-8]().
- **Maintainers**: Core developers responsible for final PR reviews and merge operations [CONTRIBUTING.md:3-8]().

Sources: [CONTRIBUTING.md:3-8]()

### Code Ownership (`CODEOWNERS`)

The root `CODEOWNERS` file assigns review responsibilities across repository subdirectories [CODEOWNERS:1-28]().

| Path Pattern | Assigned Owner / Team |
|---|---|
| `/.github/workflows/` | `@ggml-org/ci` [CODEOWNERS:31-31]() |
| `/cmake/`, `/ggml/cmake/` | `@ggerganov` [CODEOWNERS:33-33](), [CODEOWNERS:47-47]() |
| `/common/` | `@ggml-org/llama-common` [CODEOWNERS:34-34]() |
| `/ggml/src/ggml-cuda/` | `@ggml-org/ggml-cuda` [CODEOWNERS:55-55]() |
| `/ggml/src/ggml-metal/` | `@ggml-org/ggml-metal` [CODEOWNERS:61-61]() |
| `/src/models/` | `@ggml-org/llama-models` [CODEOWNERS:91-91]() |
| `/tools/server/*` | `@ggml-org/llama-server` [CODEOWNERS:103-103]() |
| `/vendor/` | `@ggerganov` [CODEOWNERS:108-108]() |

Sources: [CODEOWNERS:1-116]()

### AI Usage Policy and Guidelines (`AGENTS.md`, `CONTRIBUTING.md`)

- **Requirements**: AI-generated code is permitted, but the contributor assumes 100% responsibility for every line. Contributors must disclose AI usage, check for existing PRs, and perform a comprehensive manual review [CONTRIBUTING.md:9-28]().
- **Prohibitions**: Undisclosed AI usage, AI-written PR descriptions, commit messages, or responses to humans will result in immediate PR rejection or bans [CONTRIBUTING.md:13-15](), [AGENTS.md:48-54]().
- **Agent Instructions**: AI coding assistants must verify comprehension, guide rather than solve, avoid emdashes/unicode symbols in code, keep comments concise, and never execute `git push` or `gh pr create` on a user's behalf [AGENTS.md:58-102]().

Sources: [CONTRIBUTING.md:9-28](), [AGENTS.md:48-102]()

---

## Development Helpers and Review Skills (`skills/`)

The repository includes helper scripts and specialized agent skills under `skills/` (such as `skills/code-review/SKILL.md`) to evaluate diffs against project conventions, security pitfalls, and naming rules before opening a pull request [skills/code-review/SKILL.md:1-64]().

- **Self-Review Mode**: Analyzes uncommitted work or branch diffs (`git diff master...HEAD`) to surface potential issues locally [skills/code-review/SKILL.md:8-12]().
- **Security Scavenging**: Focuses heavily on attacker-controlled inputs such as GGUF metadata, tensor dimensions, buffer overflows, and server endpoints [skills/code-review/SKILL.md:59-64]().

Sources: [skills/code-review/SKILL.md:1-64]()

---

## Coding Standards and Python Quality Assurance

Contributors must minimize third-party dependencies, avoid unnecessary header inclusions, keep code simple, and ensure cross-platform compatibility across operating systems and hardware architectures [AGENTS.md:72-86]().

### Python Linting and Type Checks

The Python package `gguf-py` defines its build system and dependencies in `gguf-py/pyproject.toml`, targeting Python `>=3.10` with numpy, tqdm, pyyaml, and requests, while including `pytest` for testing. Linting and type checking rules are configured via repository configuration files.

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
    AgentsDoc["AGENTS.md"]
    CodeReviewSkill["skills/code-review/SKILL.md"]

    UpstreamRepo -->|"patches commits"| SyncScriptAM
    SyncScriptAM -->|"advances marker"| SyncLast
    UpstreamRepo -->|"copies files"| SyncScriptCopy
    VendorScript -->|"downloads & patches deps"| VendorDir["vendor/"]
    ContributingDoc -->|"governs PRs"| PullRequests["Pull Request Lifecycle"]
    AgentsDoc -->|"rules for AI usage"| PullRequests
    CodeOwners -->|"routes reviews"| PullRequests
    CodeReviewSkill -->|"pre-PR self-review"| PullRequests
```
Sources: [scripts/sync-ggml-am.sh:13-154](), [scripts/sync-ggml.sh:3-20](), [scripts/sync_vendor.py:8-151](), [CODEOWNERS:1-116](), [CONTRIBUTING.md:1-91](), [AGENTS.md:1-110](), [skills/code-review/SKILL.md:1-64]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/arg.cpp](common/arg.cpp)
- [common/common.cpp](common/common.cpp)
- [common/common.h](common/common.h)
- [common/http.h](common/http.h)
- [conversion/__init__.py](conversion/__init__.py)
- [conversion/base.py](conversion/base.py)
- [convert_hf_to_gguf.py](convert_hf_to_gguf.py)
- [convert_hf_to_gguf_update.py](convert_hf_to_gguf_update.py)
- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-impl.h](ggml/src/ggml-impl.h)
- [ggml/src/ggml.c](ggml/src/ggml.c)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [gguf-py/gguf/gguf_writer.py](gguf-py/gguf/gguf_writer.py)
- [gguf-py/gguf/tensor_mapping.py](gguf-py/gguf/tensor_mapping.py)
- [include/llama.h](include/llama.h)
- [src/llama-arch.cpp](src/llama-arch.cpp)
- [src/llama-arch.h](src/llama-arch.h)
- [src/llama-hparams.cpp](src/llama-hparams.cpp)
- [src/llama-hparams.h](src/llama-hparams.h)
- [src/llama-model-saver.cpp](src/llama-model-saver.cpp)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/llama-vocab.cpp](src/llama-vocab.cpp)
- [src/llama-vocab.h](src/llama-vocab.h)
- [src/llama.cpp](src/llama.cpp)
- [src/models/models.h](src/models/models.h)
- [tests/fusion/MTL.csv](tests/fusion/MTL.csv)
- [tests/test-alloc.cpp](tests/test-alloc.cpp)
- [tests/test-llama-archs.cpp](tests/test-llama-archs.cpp)
- [tools/cli/README.md](tools/cli/README.md)
- [tools/cli/cli.cpp](tools/cli/cli.cpp)
- [tools/completion/README.md](tools/completion/README.md)
- [tools/server/README.md](tools/server/README.md)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-context.h](tools/server/server-context.h)
- [tools/server/server-cors-proxy.h](tools/server/server-cors-proxy.h)
- [tools/server/server-http.cpp](tools/server/server-http.cpp)
- [tools/server/server-http.h](tools/server/server-http.h)
- [tools/server/server-models.cpp](tools/server/server-models.cpp)
- [tools/server/server-models.h](tools/server/server-models.h)
- [tools/server/server-task.cpp](tools/server/server-task.cpp)
- [tools/server/server-task.h](tools/server/server-task.h)
- [tools/server/server.cpp](tools/server/server.cpp)
- [tools/server/tests/unit/test_proxy.py](tools/server/tests/unit/test_proxy.py)
- [tools/server/tests/unit/test_router.py](tools/server/tests/unit/test_router.py)
- [tools/server/tests/unit/test_security.py](tools/server/tests/unit/test_security.py)
- [tools/server/tests/utils.py](tools/server/tests/utils.py)

</details>



## Purpose and Scope

This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout `llama.cpp` and `GGML`. It grounds high-level architecture concepts, file formats, quantization types, samplers, tokenizers, and hardware backends directly into concrete code entities and file paths. 

Sources: [include/llama.h:1-162](), [common/common.h:120-191](), [src/llama-model.cpp:43-181]()

---

## Core Library Entities

### GGUF — Model-File Container and Metadata Source

`GGUF` (GGML Universal File format) is the binary file format used by `llama.cpp` to store model weights, hyper-parameters, tokenizers, and metadata. The format is defined and manipulated via the `gguf` Python package and C/C++ loader utilities. Metadata keys are organized under namespaces such as `Keys::General` and `Keys::LLM` in `gguf-py/gguf/constants.py` [gguf-py/gguf/constants.py:21-135]().

| Term / Key | Implementation Code Symbol | Meaning / Description |
|---|---|---|
| Magic Number | `GGUF_MAGIC` | Binary magic constant (`0x46554747` / `"GGUF"`) [gguf-py/gguf/constants.py:10-10]() |
| Version | `GGUF_VERSION` | Format specification version (currently `3`) [gguf-py/gguf/constants.py:11-11]() |
| Alignment | `GGUF_DEFAULT_ALIGNMENT` | Default byte alignment for tensor data (`32` bytes) [gguf-py/gguf/constants.py:12-12]() |
| Architecture Key | `Keys::General::ARCHITECTURE` | Metadata key (`general.architecture`) defining the model family [gguf-py/gguf/constants.py:23-24]() |
| File Type Key | `Keys::General::FILE_TYPE` | Metadata key (`general.file_type`) tracking quantization/storage ftype [gguf-py/gguf/constants.py:26-27]() |

Sources: [gguf-py/gguf/constants.py:21-135](), [tools/mtmd/mtmd-model.cpp:32-81]()

### GGML — Tensor Substrate and Graph Engine

`GGML` is the underlying tensor library providing multi-dimensional tensor representations (`ggml_tensor`), computation graphs (`ggml_cgraph`), dynamic memory allocation (`ggml-alloc`), and hardware backend routing (`ggml-backend`). 

| Term | Implementation Code Symbol | Description |
|---|---|---|
| Tensor | `ggml_tensor` | Core tensor struct supporting up to `GGML_MAX_DIMS` (`4`) dimensions [ggml/include/ggml.h:43-53]() |
| Computation Graph | `ggml_cgraph` | Directed acyclic graph of tensor operations executed by backends [src/llama-graph.h:16-18]() |
| Quantization Version | `GGML_QNT_VERSION` | Version constant tracking quantization layout updates (`2`) [gguf-py/gguf/constants.py:13-13]() |

Sources: [ggml/include/ggml.h:43-53](), [ggml/src/ggml-backend.cpp:32-71]()

---

## Quantization Formats and File Types

Model weights can be stored in various floating-point and quantized representations. These are enumerated in `llama_ftype` within `include/llama.h`:

| File Type Enum | Description |
|---|---|
| `LLAMA_FTYPE_ALL_F32` | Unquantized 32-bit floating point (`f32`) [include/llama.h:118-119]() |
| `LLAMA_FTYPE_MOSTLY_F16` | 16-bit floating point (`f16`) for weights, excluding 1D tensors [include/llama.h:120-120]() |
| `LLAMA_FTYPE_MOSTLY_BF16` | 16-bit bfloat (`bf16`) representation [include/llama.h:151-151]() |
| `LLAMA_FTYPE_MOSTLY_Q4_0` | 4-bit quantization type `Q4_0` [include/llama.h:121-121]() |
| `LLAMA_FTYPE_MOSTLY_Q8_0` | 8-bit quantization type `Q8_0` [include/llama.h:126-126]() |
| `LLAMA_FTYPE_MOSTLY_IQ2_XXS` | Extremely low-bit Importance Matrix (IQ) quantization (`IQ2_XXS`) [include/llama.h:138-138]() |
| `LLAMA_FTYPE_MOSTLY_F8_E4M3` | 8-bit floating point (`f8_e4m3`) quantization [include/llama.h:161-161]() |

Sources: [include/llama.h:118-162]()

---

## Tokenizer Types

`llama.cpp` supports multiple vocabulary and tokenization algorithms, defined in `llama_vocab_type`:

| Vocab Type Enum | Algorithm / Tokenizer Family | Code Symbol |
|---|---|---|
| `LLAMA_VOCAB_TYPE_SPM` | Byte-level BPE with byte fallback (SentencePiece) [include/llama.h:74-74]() | `LLAMA_VOCAB_TYPE_SPM` |
| `LLAMA_VOCAB_TYPE_BPE` | GPT-2 style byte-level BPE [include/llama.h:75-75]() | `LLAMA_VOCAB_TYPE_BPE` |
| `LLAMA_VOCAB_TYPE_WPM` | WordPiece tokenizer (BERT) [include/llama.h:76-76]() | `LLAMA_VOCAB_TYPE_WPM` |
| `LLAMA_VOCAB_TYPE_UGM` | Unigram tokenizer (T5) [include/llama.h:77-77]() | `LLAMA_VOCAB_TYPE_UGM` |
| `LLAMA_VOCAB_TYPE_RWKV` | Greedy tokenizer for RWKV [include/llama.h:78-78]() | `LLAMA_VOCAB_TYPE_RWKV` |
| `LLAMA_VOCAB_TYPE_PLAMO2` | PLaMo-2 Aho-Corasick dynamic programming tokenizer [include/llama.h:79-79]() | `LLAMA_VOCAB_TYPE_PLAMO2` |

Sources: [include/llama.h:72-82]()

---

## Model Architecture Abbreviations

Models are registered under specific architecture enums (`llm_arch`) mapped inside `llama_model_mapping` in `src/llama-model.cpp`. Over 100 architectures are supported, including:

| Architecture Abbreviation / Enum | Model Family / Class Mapping | Code Reference |
|---|---|---|
| `LLM_ARCH_LLAMA` | Standard LLaMA / LLaMA-2 / LLaMA-3 (`llama_model_llama`) | [src/llama-model.cpp:47-48]() |
| `LLM_ARCH_LLAMA4` | LLaMA-4 architecture (`llama_model_llama4`) | [src/llama-model.cpp:49-50]() |
| `LLM_ARCH_QWEN2` | Qwen-2 transformer architecture (`llama_model_qwen2`) | [src/llama-model.cpp:99-100]() |
| `LLM_ARCH_GEMMA2` | Google Gemma 2 transformer (`llama_model_gemma2`) | [src/llama-model.cpp:161-162]() |
| `LLM_ARCH_MAMBA` / `MAMBA2` | State Space Models (SSM) (`llama_model_mamba`) | [src/llama-model.cpp:177-180]() |
| `LLM_ARCH_BERT` | BERT encoder models (`llama_model_bert`) | [src/llama-model.cpp:71-72]() |

Sources: [src/llama-model.cpp:43-181]()

---

## Token Sampling Terms

Sampling strategies control how the next token is chosen from output logits. They are configured via `common_sampler_type` in `common/common.h`:

| Sampler Type Enum | Strategy Name | Description |
|---|---|---|
| `COMMON_SAMPLER_TYPE_DRY` | DRY | Don't Repeat Yourself penalty implementation [common/common.h:122-122]() |
| `COMMON_SAMPLER_TYPE_TOP_K` | Top-K | Restricts sampling to the $K$ most likely tokens [common/common.h:123-123]() |
| `COMMON_SAMPLER_TYPE_TOP_P` | Top-P (Nucleus) | Samples from cumulative probability threshold $P$ [common/common.h:124-124]() |
| `COMMON_SAMPLER_TYPE_MIN_P` | Min-P | Discards tokens whose probability is below a fraction of the top token's probability [common/common.h:125-125]() |
| `COMMON_SAMPLER_TYPE_TEMPERATURE` | Temperature | Scales logits prior to softmax calculation [common/common.h:128-128]() |
| `COMMON_SAMPLER_TYPE_XTC` | XTC (Exclusion Top-Cut) | Removes tokens above a certain probability threshold under conditions [common/common.h:129-129]() |

Sources: [common/common.h:120-134]()

---

## Specialized Terms and Features

### KV Cache and Memory Variants
The Key-Value (KV) cache stores past attention keys and values to avoid recomputation during autoregressive generation. Advanced cache variants implemented in `src/llama-model.cpp` include:
* **ISWA**: Interleaved Sliding Window Attention (`llama_kv_cache_iswa_context`) [src/llama-model.cpp:11-12]()
* **DSA / DSV4**: Compressed and dynamic sparse cache structures (`llama_kv_cache_dsv4`) [src/llama-model.cpp:13-16]()
* **Hybrid Memory**: Combining recurrent and attention states (`llama_memory_hybrid`) [src/llama-model.cpp:17-20]()

Sources: [src/llama-model.cpp:11-21]()

### MoE Cache
Mixture of Experts (MoE) caching (`llama_moe_cache`) optimizes memory bandwidth by caching frequently accessed expert layers in device memory using a Combined Recency and Frequency (CRF) LRU eviction policy [src/llama-moe-cache.h:12-61](), [src/llama-moe-cache.cpp:21-28]().

Sources: [src/llama-moe-cache.h:12-61](), [src/llama-moe-cache.cpp:21-28]()

### Flash Attention
Flash Attention is an IO-aware exact attention algorithm reducing memory reads/writes. It is configured via graph-level fused operations (`LLM_FUSED_OP_FLASH_ATTN`) and runtime flags (`llama_flash_attn_type_name`) [src/llama.cpp:38-48](), [src/llama-graph.h:49-57]().

Sources: [src/llama.cpp:38-48](), [src/llama-graph.h:49-57]()

### Speculative Decoding and MTP
Speculative decoding accelerates generation by using a smaller draft model or Multi-Token Prediction (MTP) head to propose multiple tokens, verified in parallel by the target model. Speculative variants are enumerated in `common_speculative_type`:
* `COMMON_SPECULATIVE_TYPE_DRAFT_SIMPLE`: Standard draft model [common/common.h:178-178]()
* `COMMON_SPECULATIVE_TYPE_DRAFT_EAGLE3`: Eagle3 speculative decoding [common/common.h:179-179]()
* `COMMON_SPECULATIVE_TYPE_DRAFT_MTP`: Multi-token prediction [common/common.h:180-180]()
* `COMMON_SPECULATIVE_TYPE_DFLASH`: DFlash decoding [common/common.h:181-181]()

Sources: [common/common.h:176-191]()

### Projector Types
In multimodal architectures (e.g., Llava, Qwen2VL), visual or audio features are projected into the LLM embedding space using project types like `PROJECTOR_TYPE_MLP` and `PROJECTOR_TYPE_MLP_NORM` [tools/mtmd/models/llava.cpp:150-187]().

Sources: [tools/mtmd/models/llava.cpp:150-187]()

---

## Backend Acronyms and Hardware Terms

`llama.cpp` interfaces with hardware accelerators through the `ggml-backend` plugin system:
* **CUDA**: NVIDIA GPU backend (`ggml-backend-cuda`) supporting custom kernels (`mmq`, `mmvq`) and Flash Attention.
* **Metal**: Apple Silicon acceleration via Metal Shading Language (MSL) shaders and residency sets.
* **Vulkan**: Cross-platform compute backend using GLSL-to-SPIR-V shaders.
* **SYCL / oneAPI**: Intel hardware acceleration backend.
* **RPC**: Distributed execution backend allowing tensor offloading over network sockets via `--rpc` [tools/server/README.md:73-73]().

Sources: [src/llama.cpp:102-116](), [tools/server/README.md:73-73]()

---

## Diagrams Bridging Natural Language Concepts to Code Entities

### GGUF Metadata to Model Architecture Loading

Title: "GGUFMetadataMappingToLlamaModel"
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["ModelFile"]
        B["ArchitectureString"]
        C["ModelInstance"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        D["gguf_init_from_file"]
        E["Keys::General::ARCHITECTURE"]
        F["llm_arch"]
        G["llama_model_mapping"]
        H["llama_model_llama"]
    end

    A --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> C
```
Sources: [gguf-py/gguf/constants.py:21-25](), [src/llama-model.cpp:43-48]()

### Speculative Decoding and Sampling Pipeline

Title: "SpeculativeDecodingPipeline"
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["DraftTokens"]
        B["TargetModelVerification"]
        C["AcceptedTokens"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        D["common_speculative_type"]
        E["common_sampler"]
        F["common_sampler_sample"]
        G["common_sampler_accept"]
    end

    A --> D
    D --> E
    E --> F
    F --> G
    G --> C
```
Sources: [common/common.h:176-191](), [tools/server/server-context.cpp:84-91]()

Sources: [common/common.h:176-191](), [tools/server/server-context.cpp:84-91]()