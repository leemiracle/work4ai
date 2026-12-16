<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.cpp · page 1 Overview · fetched 2026-11-26 -->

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

