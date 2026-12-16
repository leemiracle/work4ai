<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [CITATION.cff](CITATION.cff)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.compiler](Dockerfile.compiler)
- [Dockerfile.manylinux](Dockerfile.manylinux)
- [Jenkinsfile](Jenkinsfile)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [dev-requirements.txt](dev-requirements.txt)
- [docs/Contributors_Guide.rst](docs/Contributors_Guide.rst)
- [docs/conceptual/CK-Tile-intra-inter-wave.rst](docs/conceptual/CK-Tile-intra-inter-wave.rst)
- [docs/conceptual/Composable-Kernel-math.rst](docs/conceptual/Composable-Kernel-math.rst)
- [docs/conceptual/Composable-Kernel-structure.rst](docs/conceptual/Composable-Kernel-structure.rst)
- [docs/conceptual/ck_tile/buffer_views.rst](docs/conceptual/ck_tile/buffer_views.rst)
- [docs/conceptual/ck_tile/convolution_example.rst](docs/conceptual/ck_tile/convolution_example.rst)
- [docs/conceptual/ck_tile/coordinate_movement.rst](docs/conceptual/ck_tile/coordinate_movement.rst)
- [docs/conceptual/ck_tile/index.rst](docs/conceptual/ck_tile/index.rst)
- [docs/conceptual/ck_tile/introduction_motivation.rst](docs/conceptual/ck_tile/introduction_motivation.rst)
- [docs/conceptual/ck_tile/terminology.rst](docs/conceptual/ck_tile/terminology.rst)
- [docs/conf.py](docs/conf.py)
- [docs/data/reference/precision-support.yaml](docs/data/reference/precision-support.yaml)
- [docs/index.rst](docs/index.rst)
- [docs/install/Composable-Kernel-build.rst](docs/install/Composable-Kernel-build.rst)
- [docs/install/Composable-Kernel-install.rst](docs/install/Composable-Kernel-install.rst)
- [docs/reference/Composable-Kernel-Glossary.rst](docs/reference/Composable-Kernel-Glossary.rst)
- [docs/reference/Composable-Kernel-wrapper.rst](docs/reference/Composable-Kernel-wrapper.rst)
- [docs/reference/Composable_Kernel_custom_types.rst](docs/reference/Composable_Kernel_custom_types.rst)
- [docs/reference/Composable_Kernel_data_type_support.rst](docs/reference/Composable_Kernel_data_type_support.rst)
- [docs/reference/Composable_Kernel_supported_scalar_types.rst](docs/reference/Composable_Kernel_supported_scalar_types.rst)
- [docs/reference/Composable_Kernel_vector_utilities.rst](docs/reference/Composable_Kernel_vector_utilities.rst)
- [docs/sphinx/_toc.yml.in](docs/sphinx/_toc.yml.in)
- [docs/sphinx/requirements.txt](docs/sphinx/requirements.txt)
- [docs/tutorial/Composable-Kernel-examples.rst](docs/tutorial/Composable-Kernel-examples.rst)
- [example/CMakeLists.txt](example/CMakeLists.txt)
- [groovy/vars/ck.groovy](groovy/vars/ck.groovy)
- [include/ck/ck.hpp](include/ck/ck.hpp)
- [include/ck/config.h.in](include/ck/config.h.in)
- [include/ck/host_utility/device_prop.hpp](include/ck/host_utility/device_prop.hpp)
- [include/ck/utility/amd_buffer_addressing.hpp](include/ck/utility/amd_buffer_addressing.hpp)
- [include/ck/utility/amd_buffer_addressing_builtins.hpp](include/ck/utility/amd_buffer_addressing_builtins.hpp)
- [include/ck/utility/amd_inline_asm.hpp](include/ck/utility/amd_inline_asm.hpp)
- [include/ck/utility/amd_transpose_load.hpp](include/ck/utility/amd_transpose_load.hpp)
- [include/ck/utility/dynamic_buffer.hpp](include/ck/utility/dynamic_buffer.hpp)
- [include/ck_tile/core.hpp](include/ck_tile/core.hpp)
- [include/ck_tile/core/arch/amd_buffer_addressing.hpp](include/ck_tile/core/arch/amd_buffer_addressing.hpp)
- [include/ck_tile/core/arch/amd_buffer_addressing_builtins.hpp](include/ck_tile/core/arch/amd_buffer_addressing_builtins.hpp)
- [include/ck_tile/core/arch/arch.hpp](include/ck_tile/core/arch/arch.hpp)
- [include/ck_tile/core/arch/utility.hpp](include/ck_tile/core/arch/utility.hpp)
- [include/ck_tile/core/config.hpp](include/ck_tile/core/config.hpp)
- [include/ck_tile/core/numeric/pk_int4.hpp](include/ck_tile/core/numeric/pk_int4.hpp)
- [include/ck_tile/core/numeric/vector_type.hpp](include/ck_tile/core/numeric/vector_type.hpp)
- [include/ck_tile/core/tensor/buffer_view.hpp](include/ck_tile/core/tensor/buffer_view.hpp)
- [library/src/tensor_operation_instance/gpu/CMakeLists.txt](library/src/tensor_operation_instance/gpu/CMakeLists.txt)
- [library/src/tensor_operation_instance/gpu/gemm_bilinear/device_gemm_bilinear_xdl_c_shuffle_f16_f16_f16_f16_mk_nk_mn_mn_instance.cpp](library/src/tensor_operation_instance/gpu/gemm_bilinear/device_gemm_bilinear_xdl_c_shuffle_f16_f16_f16_f16_mk_nk_mn_mn_instance.cpp)
- [profiler/CMakeLists.txt](profiler/CMakeLists.txt)
- [profiler/src/CMakeLists.txt](profiler/src/CMakeLists.txt)
- [profiler/src/profiler.cpp](profiler/src/profiler.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/ck_tile/gemm_mx/CMakeLists.txt](test/ck_tile/gemm_mx/CMakeLists.txt)
- [test/s_prefetch_op/CMakeLists.txt](test/s_prefetch_op/CMakeLists.txt)
- [test/s_prefetch_op/s_prefetch_op.cpp](test/s_prefetch_op/s_prefetch_op.cpp)
- [test/s_prefetch_op/s_prefetch_op_util.hpp](test/s_prefetch_op/s_prefetch_op_util.hpp)
- [test_data/requirements.txt](test_data/requirements.txt)

</details>





## Purpose and Scope
Composable Kernel (CK) is a high-performance GPU kernel framework targeting AMD GPUs, designed primarily for deep learning workloads. It implements a tile-based programming model using HIP C++ to achieve performance portability across various AMD GPU architectures, including GFX9, GFX11, and GFX12 series. The framework leverages extensive template metaprogramming, compile-time code generation, and architecture-specific intrinsics to deliver efficient kernel implementations adaptable to different hardware capabilities.

Composable Kernel serves as the foundational infrastructure for tensor operations such as GEMM (general matrix multiplication), FMHA (fused multi-head attention), grouped convolutions, and various normalization and reduction operations, enabling both research exploration and production deployment in AMD GPU-accelerated environments.

Sources: [`README.md:1-25`](), [`CMakeLists.txt:1-50`]()

## Major Framework Components
Composable Kernel is composed of several key architectural sub-systems that collectively enable kernel generation, dispatch, execution, and performance analysis:

| Major Component         | Description                                                                                   | Key Code Paths / Namespaces                                   |
|-------------------------|-----------------------------------------------------------------------------------------------|--------------------------------------------------------------|
| **Legacy CK**           | Traditional gridwise, blockwise, and threadwise tensor operation framework supporting various classic kernels and pipelines | [`include/ck/tensor_operation/gpu/`]()                        |
| **ck_tile**             | Modern lightweight tile-based programming abstractions emphasizing composability, modularity, and expressive GPU kernel programming | [`include/ck_tile/`]()                                        |
| **Dispatcher**          | Code generation and unified kernel dispatch system controlling architecture-based kernel filtering and launching  | [`dispatcher/include/`]()                                     |
| **Tile Engine**         | Per-operation instance builders, JSON-based tuning configuration, benchmarking harnesses, and validation tools | [`tile_engine/`]()                                           |
| **Experimental Builder**| Experimental compile-time reflection-based instance construction system supporting future architectures and flexible algorithm traits | [`experimental/builder/`]()                                  |
| **Library Instances**   | Pre-compiled device operation instance factories for GEMM, MHA, grouped convolution, and more | [`library/src/tensor_operation_instance/gpu/`]()             |
| **Profiler**            | Performance benchmarking and correctness verification executable (`ckProfiler`)               | [`profiler/src/profiler.cpp`]()                              |

These components work in conjunction to ensure extensibility, maintainability, and performance across a broad range of problem sizes, data types, and GPU architectures.

Sources: [`CMakeLists.txt:55-75`](), [`profiler/src/profiler.cpp:1-35`]()

## Architecture and Data Flow
Composable Kernel abstracts the development stack into several well-defined layers, each responsible for specific roles in the kernel lifecycle, from host API calls to GPU execution:

```mermaid
graph TB
    subgraph "Client Layer"
        ClientAPI["Client Application / ckProfiler<br/>profiler/src/profiler.cpp"]
    end
    
    subgraph "Dispatch and Instance Layer"
        CKDispatcher["CK Tile Dispatcher<br/>dispatcher/include/ck_tile/dispatcher.hpp"]
        InstLib["Library Instances<br/>library/src/tensor_operation_instance/gpu/device_gemm_instance.cpp"]
    end
    
    subgraph "Kernel and Pipeline Layer"
        KernelTmpl["Kernel Templates<br/>include/ck_tile/ops/gemm/kernel/gemm_kernel.hpp"]
        PipelineImpl["Pipeline Implementations<br/>include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg.hpp"]
    end
    
    subgraph "Tile and Core Infrastructure"
        TileOps["Tile Operations & Views<br/>include/ck_tile/core/tensor/tensor_view.hpp"]
        ArchLayer["Architecture Layer & Intrinsics<br/>include/ck/ck.hpp"]
    end
    
    ClientAPI --> CKDispatcher
    ClientAPI --> InstLib
    CKDispatcher --> KernelTmpl
    InstLib --> KernelTmpl
    KernelTmpl --> PipelineImpl
    PipelineImpl --> TileOps
    TileOps --> ArchLayer
```

### Explanation of Layers:
- **Client Layer**: Entry points such as application code and the `ckProfiler` benchmarking tool issue requests to execute specific tensor operations (e.g., GEMM).
- **Dispatch and Instance Layer**: The Dispatcher centrally manages kernel selection, configuration, and launching, while the Library Instances provide precompiled specialized kernel instances fine-tuned for performance.
- **Kernel and Pipeline Layer**: Templates implement the concrete GPU kernels using pipeline classes that capture specific algorithmic and scheduling strategies (e.g., double-buffering, asynchronous pipeline stages).
- **Tile and Core Infrastructure**: Provides low-level abstractions for tensor views, tile operations, and architecture-specific intrinsics facilitating efficient data movement, computation, and memory access patterns.

This modular design decouples concerns between operation specification, kernel instantiation, and hardware-specific execution optimizations.

Sources: [`profiler/src/profiler.cpp:1-35`](), [`include/ck/ck.hpp:1-50`](), [`library/src/tensor_operation_instance/gpu/CMakeLists.txt:1-50`]()

## Code Generation and Instance Generation Flow
These kernels support many variants for operand data types, layouts, and tile sizes. To manage this complexity, Composable Kernel uses an extensive code generation system along with CMake-based instance filtering, producing optimal kernel binaries tailored for the target device and workload.

```mermaid
graph LR
    subgraph "Python Codegen"
        PyCodegen["Python Codegen Scripts<br/>example/ck_tile/01_fmha/codegen/ops/fmha_fwd.py"]
    end
    
    subgraph "Build Configuration"
        CMakeBuild["CMake Build System<br/>CMakeLists.txt"]
        FilterLogic["Instance Filtering<br/>add_instance_library() in<br/>library/src/tensor_operation_instance/gpu/CMakeLists.txt"]
    end
    
    subgraph "Generated Artifacts"
        CompiledObjs["Object Files / Static Libraries<br/>libcomposable_kernel.a"]
    end
    
    PyCodegen --> CMakeBuild
    CMakeBuild --> FilterLogic
    FilterLogic --> CompiledObjs
```

- **Python Codegen**: Generates source code for thousands of kernel variants programmatically, reflecting algorithmic parameters.
- **Build Configuration**: CMake orchestrates compilation, invoking instance filtering logic to include only relevant kernels based on platform and data type.
- **Generated Artifacts**: Compiled into static libraries for linking into client applications.

This approach balances flexibility and compilation efficiency, allowing aggressive specialization without undue build overhead.

Sources: [`CMakeLists.txt:1-100`](), [`library/src/tensor_operation_instance/gpu/CMakeLists.txt:1-50`]()

## Hardware Architectures and Feature Support Matrix
Composable Kernel supports a wide range of AMD GPU architectures. Feature macros and capabilities are centrally managed in headers such as [`include/ck/ck.hpp`](include/ck/ck.hpp) and configure available instruction sets, memory models, and specializations.

| Architecture Family | GPU Targets                  | Instruction Set and Features                                  |
|---------------------|-----------------------------|-------------------------------------------------------------|
| **GFX9 (CDNA/Polaris)** | `gfx908`, `gfx90a`, `gfx942`, `gfx950` | Wave64 execution, MFMA instructions, BF16 1K ops, native FP8 support on `gfx942+`, microscaling (MX) support |
| **GFX10 (RDNA2)**      | `gfx1030`, `gfx1031`, ..., `gfx1036` | Wave32, Data-Level Parallelism (DPP), scalar memory ops    |
| **GFX11 (RDNA3)**      | `gfx1100` - `gfx1153`         | Wave32, WMMA matrix instructions, improved prefetching     |
| **GFX12 (RDNA4)**      | `gfx1200`, `gfx1201`, `gfx1250` | Wave32, WMMA/SMFMAC support for native FP8, advanced transpose-load pipelines |

Architecture detection is performed via predefined macros supported by the HIP compiler and confirmed during CMake configuration through GPU_TARGETS options. This enables conditional compilation and microarchitecture-specific optimizations.

Sources: [`include/ck/ck.hpp:50-135`](), [`CMakeLists.txt:148-200`]()

## Detailed Component Descriptions

### Legacy CK
The legacy CK infrastructure implements a gridwise+blockwise+threadwise programming model, organized around templated device operation classes.

- Contains traditional tensor operation implementations supporting a wide range of layouts and quantization modes.
- Provides foundational low-level kernels used as references and fallbacks.
- Located primarily under [`include/ck/tensor_operation/gpu/`](include/ck/tensor_operation/gpu/).

### ck_tile
ck_tile represents the modernized tile-based programming model, allowing fine-grained control over tensor slicing, addressing, and composability through:

- Tile distributions, tile reorderings, and coordinate transformations.
- Lightweight containers and views like `BufferView` and `TensorView`.
- Kernel pipelines optimized for various AMD GPU features.
- Source located under [`include/ck_tile/`](include/ck_tile/).

### Dispatcher
The CK Tile Dispatcher system unifies the kernel launching process across operation types and GPU architectures:

- Facilitates code generation of kernel dispatch wrappers.
- Applies filtering heuristics to select the best kernel instance at runtime or compile time.
- Exposes bindings to Python and C++ client APIs.
- Source under [`dispatcher/include/`](dispatcher/include/).

### Tile Engine
Tile Engine automates the building and tuning of kernel instances per operation class (e.g., GEMM, convolution):

- Uses JSON tuning parameters to configure tile sizes, block shapes, and stages.
- Provides Python harnesses for benchmarking and validation.
- Located under [`tile_engine/`](tile_engine/).

### Experimental Builder
This experimental submodule supports reflective compile-time traits and algorithm concepts critical for next-generation CK instance factories:

- Enables flexible factory patterns and trait-based dispatch.
- Includes conv_traits, algorithm descriptions, and supporting APIs.
- Found in [`experimental/builder/`](experimental/builder/).

### Library Instances
Precompiled collections of device operation instances reduce application build times and offer high performance:

- Include specialized instances for GEMM, MHA, grouped convolutions, and quantized operations.
- Organized under [`library/src/tensor_operation_instance/gpu/`](library/src/tensor_operation_instance/gpu/).

### Profiler
`ckProfiler` is a standalone benchmarking and correctness verification tool:

- Tests a broad range of kernel instances and parameter combinations.
- Outputs performance metrics and correctness statistics.
- Source at [`profiler/src/profiler.cpp`](profiler/src/profiler.cpp).

Sources: Various as annotated above.

## Summary Diagram: From Natural Language Concepts to Code Entities
```mermaid
graph LR
    subgraph "High-Level Concepts"
        GEMM["GEMM (Matrix Multiply)"]
        FMHA["FMHA (Fused Multi-Head Attention)"]
        Conv["Grouped Convolution"]
        Profiler["Performance Profiler"]
    end

    subgraph "CK Framework Components"
        LegacyCK["Legacy CK Framework<br/>include/ck/tensor_operation/gpu/"]
        CkTile["Modern ck_tile Model<br/>include/ck_tile/"]
        Dispatcher["CK Tile Dispatcher<br/>dispatcher/include/"]
        TileEngine["Tile Engine Instance Builders<br/>tile_engine/"]
        LibraryInstances["Precompiled Instance Libraries<br/>library/src/tensor_operation_instance/gpu/"]
        ProfilerCode["ckProfiler<br/>profiler/src/profiler.cpp"]
        ExperimentalBuilder["Experimental Builder<br/>experimental/builder/"]
    end

    GEMM --> LegacyCK
    GEMM --> CkTile
    GEMM --> LibraryInstances

    FMHA --> LegacyCK
    FMHA --> CkTile
    FMHA --> LibraryInstances

    Conv --> LegacyCK
    Conv --> CkTile
    Conv --> LibraryInstances

    Dispatcher --> CkTile
    Dispatcher --> LibraryInstances

    TileEngine --> CkTile
    TileEngine --> LibraryInstances

    Profiler --> ProfilerCode
    Profiler --> Dispatcher
    Profiler --> LibraryInstances

    ExperimentalBuilder -. supports .-> TileEngine
    ExperimentalBuilder -. enables .-> LibraryInstances
```

Sources: All above references.

---

This overview establishes the core components, layers, and workflows of the Composable Kernel library, providing a foundation for deeper technical exploration in subsequent sections.

---

