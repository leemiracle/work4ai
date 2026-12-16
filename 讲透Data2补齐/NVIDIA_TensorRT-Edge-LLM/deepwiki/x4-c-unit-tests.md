<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page C++ Unit Tests · fetched 2026-11-22 -->

# C++ Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)

</details>



## 1. Purpose and Scope

The `unittests/cpp` directory houses the Google Test (`gtest`)-based unit testing infrastructure for TensorRT-Edge-LLM. The test suite validates correctness, performance characteristics, and robustness across all core C++ libraries (`edgellmCore`, `edgellmKernels`, `edgellmTokenizer`, `edgellmBuilder`), custom TensorRT plugins, request scheduling logic, and tokenization backends. 

The test harness operates in close conjunction with the CMake build system (`[cpp/CMakeLists.txt:1-166]()`), ensuring that CUDA kernels, memory management primitives, and runtime components maintain strict regression protection across target architectures (including SM 80, 86, 89, 100, 101, and 120 as configured in `[cpp/CMakeLists.txt:45-53]()`).

Sources: `[cpp/CMakeLists.txt:1-166]()`

---

## 2. Structure of `unittests/cpp` and Test Discovery

The unit tests are structured to mirror the underlying library hierarchy of the C++ runtime. Each component maintains dedicated test suites that isolate individual CUDA kernels, memory allocators, execution executors, and parser bindings.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Kernel Unit Tests"]
        B["Runtime & Memory Tests"]
        C["Plugin Validation Tests"]
        D["Scheduler & Tokenizer Tests"]
    end
    subgraph "Code Entity Space"
        E["unittests/cpp/kernels/"]
        F["unittests/cpp/runtime/"]
        G["unittests/cpp/plugins/"]
        H["unittests/cpp/scheduler/"]
        I["unittests/cpp/tokenizer/"]
    end
    A --> E
    B --> F
    C --> G
    D --> H
    D --> I
```

Sources: `[cpp/CMakeLists.txt:1-166]()`

---

## 3. Detailed Testing Domains

The test suite covers several critical functional domains within the C++ runtime architecture:

### 3.1 Kernel Unit Tests (`unittests/cpp/kernels/`)
Tests individual low-level CUDA and CuTe DSL kernels. This includes FlashMulti-Head Attention (FMHA), XQA decode attention kernels (`[cpp/CMakeLists.txt:94-96]()`), Mixture of Experts (MoE) routing and GEMM kernels, Mamba state-space models, GatedDeltaNet (GDN), QSA indexer kernels (`[cpp/CMakeLists.txt:100-102]()`), and speculative decoding verification routines.

### 3.2 Runtime and Memory Tests (`unittests/cpp/runtime/`)
Validates the core `Tensor` memory management system, consumer-producer synchronization patterns, KV cache allocation, hybrid caching layers, and the `ContextCacheManager` paged cache reuse mechanism. Tests also verify graph capture execution flows within `EngineExecutor`.

### 3.3 TensorRT Plugin Tests (`unittests/cpp/plugins/`)
Exercises custom TensorRT plugin implementations, ensuring proper serialization, deserialization, and enqueue execution for `AttentionPlugin`, `MambaPlugin`, GatedDeltaNet, INT4/NVFP4 MoE plugins, ViT attention modules, and DFlash speculative decoding plugins. JIT compilation artifacts managed by `[cpp/CMakeLists.txt:88-151]()` are validated for correctness across target SM versions.

### 3.4 Scheduler and Tokenizer Tests (`unittests/cpp/scheduler/`, `unittests/cpp/tokenizer/`)
Evaluates the request queueing, batching policies, and scheduling algorithms that drive the inference loop. Tokenizer tests verify encoding and decoding accuracy for Llama and Qwen vocabulary mappings, special token handling, and chat template tokenization parity.

```mermaid
graph TD
    subgraph "Test Execution Flow"
        J["GTest Main Entry"] --> K["TestFixture Setup"]
        K --> L["Initialize CUDA Context / TRT Engine"]
        L --> M["Execute Target Kernel / Plugin / Scheduler"]
        M --> N["Verify Tensors against Reference Outputs"]
        N --> O["Teardown & Memory Cleanup"]
    end
    classDef default fill:none,stroke:#000,stroke-width:2px;
```

Sources: `[cpp/CMakeLists.txt:1-166]()`

---

## 4. Shared Support Helpers and Test Resources

To reduce boilerplate across test suites, `unittests/cpp` utilizes a set of shared support helpers and test resources:
- **Test Fixtures**: Common base classes that manage CUDA stream creation, memory allocators, and TensorRT logger redirection.
- **Assertion Macros**: Custom gtest matchers and check macros aligned with `cpp/common` utilities to validate floating-point tolerances, tensor shape equality, and CUDA error codes.
- **Golden Test Resources**: Reference input tensors, prompt datasets, and expected output token sequences stored alongside tests to facilitate end-to-end regression verification.

Sources: `[cpp/CMakeLists.txt:1-166]()`

---

## 5. CMake Integration and Build Targets

Unit test binaries are integrated directly into the CMake build tree. The root build configuration establishes compilation flags (`-Wall -Wextra -Wno-unknown-pragmas`, `--expt-relaxed-constexpr`, and release line info flags as defined in `[cpp/CMakeLists.txt:12-30]`) and links test executables against static core libraries (`edgellmCore`, `edgellmKernels`, `edgellmTokenizer`). 

Conditional compilation rules for FMHA cubins (`[cpp/CMakeLists.txt:41-86]`) and embedded JIT source generation (`[cpp/CMakeLists.txt:88-156]`) ensure that test executables correctly build and run against the exact set of compiled architectures specified by `CMAKE_CUDA_ARCHITECTURES`.

Sources: `[cpp/CMakeLists.txt:1-166]()`

---

