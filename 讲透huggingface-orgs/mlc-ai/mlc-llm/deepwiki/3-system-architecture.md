<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-llm · page 3 System Architecture · fetched 2026-11-18 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [android/README.md](android/README.md)
- [android/mlc4j/CMakeLists.txt](android/mlc4j/CMakeLists.txt)
- [android/mlc4j/src/cpp/tvm_runtime.h](android/mlc4j/src/cpp/tvm_runtime.h)
- [cpp/json_ffi/json_ffi_engine.cc](cpp/json_ffi/json_ffi_engine.cc)
- [cpp/multi_gpu/builtin.cc](cpp/multi_gpu/builtin.cc)
- [cpp/multi_gpu/multi_gpu_loader.cc](cpp/multi_gpu/multi_gpu_loader.cc)
- [cpp/serve/config.cc](cpp/serve/config.cc)
- [cpp/serve/config.h](cpp/serve/config.h)
- [cpp/serve/data.cc](cpp/serve/data.cc)
- [cpp/serve/data.h](cpp/serve/data.h)
- [cpp/serve/engine.cc](cpp/serve/engine.cc)
- [cpp/serve/engine.h](cpp/serve/engine.h)
- [cpp/serve/event_trace_recorder.cc](cpp/serve/event_trace_recorder.cc)
- [cpp/serve/function_table.cc](cpp/serve/function_table.cc)
- [cpp/serve/function_table.h](cpp/serve/function_table.h)
- [cpp/serve/model.cc](cpp/serve/model.cc)
- [cpp/serve/model.h](cpp/serve/model.h)
- [cpp/serve/radix_tree.cc](cpp/serve/radix_tree.cc)
- [cpp/serve/request.cc](cpp/serve/request.cc)
- [cpp/serve/request.h](cpp/serve/request.h)
- [cpp/serve/request_state.cc](cpp/serve/request_state.cc)
- [cpp/serve/request_state.h](cpp/serve/request_state.h)
- [cpp/serve/threaded_engine.cc](cpp/serve/threaded_engine.cc)
- [cpp/serve/threaded_engine.h](cpp/serve/threaded_engine.h)
- [cpp/tokenizers/streamer.cc](cpp/tokenizers/streamer.cc)
- [cpp/tokenizers/tokenizers.cc](cpp/tokenizers/tokenizers.cc)
- [ios/MLCSwift/Package.swift](ios/MLCSwift/Package.swift)
- [ios/MLCSwift/Sources/ObjC/LLMEngine.mm](ios/MLCSwift/Sources/ObjC/LLMEngine.mm)
- [ios/README.md](ios/README.md)
- [site/index.md](site/index.md)
- [web/Makefile](web/Makefile)
- [web/emcc/mlc_wasm_runtime.cc](web/emcc/mlc_wasm_runtime.cc)

</details>



## Purpose and Scope

This document provides a comprehensive architectural overview of the MLC LLM system. It describes the interaction between the two major phases (compile-time and runtime), the role of TVM/Relax as the compiler backend, and how the C++ engine, Python serving layer, and mobile SDKs fit together to enable high-performance LLM deployment across diverse platforms.

For detailed information about specific subsystems, see:
- Compilation pipeline implementation: [Compilation System](#4)
- C++ runtime engine internals: [C++ Runtime Engine](#5)
- Python serving layer: [Python Serving Layer](#6)
- Platform-specific deployment: [Deployment Guide](#7)

**Sources**: [README.md:16-18](), [site/index.md:9-13]()

---

## Core Design Principles

MLC LLM is built on three fundamental architectural principles:

### 1. Compilation-Runtime Separation
Models are compiled once into optimized executables and can be deployed repeatedly across different platforms without recompilation. The compilation system transforms high-level model definitions into hardware-specific kernels, while the runtime engine executes these compiled artifacts.

### 2. Universal Cross-Platform Portability
A single codebase supports NVIDIA, AMD, Apple, and Intel GPUs, as well as mobile devices (iOS, Android) and web browsers. This is achieved through TVM's abstraction layer and platform-specific backends (CUDA, Metal, Vulkan, OpenCL, WebGPU).

### 3. ML Compilation for Performance
Rather than relying on fixed operator libraries, MLC LLM uses machine learning compilation (MLC) to automatically generate optimized kernels for each target hardware, enabling peak performance without manual tuning.

**Sources**: [README.md:10-63]()

---

## Overall System Architecture

The following diagram bridges the high-level system components with the specific code entities that implement them.

```mermaid
graph TB
    subgraph "User Interface & Serving Layer"
        REST["FastAPI Server<br/>(openai_entrypoints.py)"]
        PY_ENGINE["AsyncMLCEngine<br/>(python/mlc_llm/serve/engine.py)"]
        JSON_FFI["JSONFFIEngine<br/>(cpp/json_ffi/json_ffi_engine.cc)"]
    end
    
    subgraph "C++ Runtime Core (cpp/serve/)"
        ENGINE["ThreadedEngine<br/>(threaded_engine.cc)"]
        ESTATE["EngineState<br/>(engine_state.h)"]
        ACTIONS["EngineAction<br/>(engine_actions/action.h)"]
        MODEL["ModelImpl<br/>(model.cc)"]
        FTABLE["FunctionTable<br/>(function_table.cc)"]
    end
    
    subgraph "Compiler Backend (TVM Unity)"
        RELAX["Relax IR<br/>(High-level Graph)"]
        TIR["TensorIR<br/>(Low-level Kernels)"]
        VM["VirtualMachine<br/>(Execution)"]
    end

    subgraph "Hardware Abstraction"
        DAPI["DeviceAPI<br/>(CUDA/Metal/Vulkan/OpenCL)"]
        DISCO["Disco Session<br/>(Multi-GPU)"]
    end
    
    REST --> PY_ENGINE
    PY_ENGINE --> JSON_FFI
    JSON_FFI --> ENGINE
    ENGINE --> ESTATE
    ENGINE --> ACTIONS
    ACTIONS --> MODEL
    MODEL --> FTABLE
    FTABLE --> DISCO
    FTABLE --> VM
    VM --> DAPI
```

The system consists of three major layers:
1.  **Serving Layer**: Manages OpenAI-compatible API endpoints and asynchronous request handling in Python.
2.  **Runtime Core**: A high-performance C++ engine (`ThreadedEngine`) that manages the request lifecycle, KV cache, and model execution.
3.  **Compiler Backend**: TVM Unity (Relax/TensorIR) provides the optimized kernels and execution environment (VM).

**Sources**: [cpp/serve/engine.cc:6-37](), [cpp/json_ffi/json_ffi_engine.cc:21-28](), [cpp/serve/model.cc:31-37]()

---

## Compilation vs Runtime Separation

MLC LLM strictly separates the compilation phase from the runtime phase, enabling a "compile once, deploy everywhere" workflow.

```mermaid
graph LR
    subgraph "Compile-Time (mlc_llm compile)"
        MOD["Model Definition<br/>(nn.Module)"]
        TRANS["TVM Passes<br/>(Fusion/Layout)"]
        GEN["Code Generation<br/>(nvcc/llvm/metal)"]
        MOD --> TRANS --> GEN
    end
    
    subgraph "Artifacts"
        LIB["Model Library<br/>(.so / .tar / .wasm)"]
        CFG["mlc-chat-config.json"]
        WGT["Quantized Weights"]
    end
    
    subgraph "Runtime (MLCEngine)"
        LOAD["Model::Create<br/>(model.cc)"]
        EXEC["Engine::Step<br/>(engine.cc)"]
        LOAD --> EXEC
    end
    
    GEN --> LIB
    LIB --> LOAD
    CFG --> LOAD
    WGT --> LOAD
```

### Compilation Phase
During compilation, the system:
1.  Converts model weights to quantized format.
2.  Generates `mlc-chat-config.json` using `gen_config`.
3.  Compiles the model through TVM's optimization pipeline into a `Module`.

### Runtime Phase
During runtime, the `Model::Create` function [cpp/serve/model.cc:31-37]() loads the compiled library and weights. The `ThreadedEngine` [cpp/serve/threaded_engine.cc]() then orchestrates inference by executing `EngineAction` steps such as prefill and decode.

**Sources**: [cpp/serve/model.cc:31-37](), [cpp/serve/engine.cc:176-182]()

---

## C++ Engine Architecture

The C++ engine is the heart of MLC LLM, responsible for high-throughput, low-latency inference.

```mermaid
graph TD
    subgraph "Request Management"
        REQ["Request<br/>(request.h)"]
        RSTATE["RequestState<br/>(request_state.h)"]
        MSTATE["RequestModelState<br/>(request_state.h)"]
    end

    subgraph "Engine Components"
        TE["ThreadedEngine"]
        ES["EngineState"]
        PC["PrefixCache"]
    end

    subgraph "Execution Flow"
        STEP["Engine::Step()"]
        ACT["EngineAction"]
        PRE["PrefillAction"]
        DEC["DecodeAction"]
    end

    REQ --> RSTATE
    RSTATE --> MSTATE
    TE --> ES
    ES --> PC
    TE --> STEP
    STEP --> ACT
    ACT --> PRE
    ACT --> DEC
```

### Key Components:
*   **`EngineState`**: Maintains the `running_queue` and `waiting_queue` of requests [cpp/serve/engine_state.h]().
*   **`RequestModelState`**: Stores the state of a request (tokens, slots, grammar) for a specific model [cpp/serve/request_state.h:36-127]().
*   **`FunctionTable`**: A registry of TVM PackedFunctions (e.g., `prefill`, `decode`) that the engine calls to perform tensor computations [cpp/serve/function_table.h:48-144]().
*   **`ModelImpl`**: Implements high-level operations like `TokenEmbed`, `BatchPrefill`, and `BatchDecode` by dispatching to the `FunctionTable` [cpp/serve/model.cc:58-182]().

**Sources**: [cpp/serve/request_state.h:36-127](), [cpp/serve/function_table.h:48-144](), [cpp/serve/model.cc:58-182]()

---

## Multi-GPU and Distributed Execution

MLC LLM uses **Disco** (TVM's distributed runtime) to support multi-GPU execution via tensor and pipeline parallelism.

```mermaid
graph TB
    subgraph "Disco Session (cpp/serve/function_table.cc)"
        SESS["Session<br/>(runtime.disco.Session)"]
        WORKER0["Worker 0<br/>(Control)"]
        WORKERN["Worker N<br/>(Compute)"]
    end

    subgraph "Distributed Operations"
        LOAD["LoadParams<br/>(multi_gpu_loader.cc)"]
        CALL["CallPacked<br/>(AllReduce/Broadcast)"]
    end

    SESS --> WORKER0
    SESS --> WORKERN
    WORKER0 --> LOAD
    WORKERN --> LOAD
    WORKER0 --> CALL
```

When `num_shards` or `num_stages` is greater than 1, the `FunctionTable` initializes a Disco session [cpp/serve/function_table.cc:67-101](). It uses `runtime.disco.load_vm_module` to load the model across all workers and wraps session functions as `PackedFunc` for the engine to call transparently [cpp/serve/function_table.cc:53-65]().

**Sources**: [cpp/serve/function_table.cc:53-101](), [cpp/multi_gpu/multi_gpu_loader.cc:1-20]()

---

## Mobile and Web Integration

The architecture is designed to be embedded into various environments via a unified FFI layer.

### JSONFFIEngine
The `JSONFFIEngine` [cpp/json_ffi/json_ffi_engine.cc:21-29]() provides a string-based interface (JSON) that is easy to call from language-specific wrappers:
*   **iOS**: Wrapped by `LLMEngine.mm` (ObjC++) and `MLCEngine.swift` [ios/MLCSwift/Sources/ObjC/LLMEngine.mm]().
*   **Android**: Integrated via the `mlc4j` JNI layer [android/mlc4j/CMakeLists.txt]().
*   **Web**: Compiled to WebAssembly and interacted with via `WebLLM` [web/Makefile]().

**Sources**: [cpp/json_ffi/json_ffi_engine.cc:21-29](), [ios/MLCSwift/Sources/ObjC/LLMEngine.mm:27-122](), [README.md:47-58]()

---

