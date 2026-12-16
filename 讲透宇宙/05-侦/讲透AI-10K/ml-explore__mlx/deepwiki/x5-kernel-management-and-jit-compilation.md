<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · extra page Kernel Management and JIT Compilation · fetched 2026-11-19 -->

# Kernel Management and JIT Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/metal/CMakeLists.txt](mlx/backend/metal/CMakeLists.txt)
- [mlx/backend/metal/jit/includes.h](mlx/backend/metal/jit/includes.h)
- [mlx/backend/metal/jit_kernels.cpp](mlx/backend/metal/jit_kernels.cpp)
- [mlx/backend/metal/kernels.h](mlx/backend/metal/kernels.h)
- [mlx/backend/metal/kernels/CMakeLists.txt](mlx/backend/metal/kernels/CMakeLists.txt)
- [mlx/backend/metal/make_compiled_preamble.sh](mlx/backend/metal/make_compiled_preamble.sh)
- [mlx/backend/metal/nojit_kernels.cpp](mlx/backend/metal/nojit_kernels.cpp)

</details>



This document describes the Metal backend's kernel management system and its dual compilation strategy: pre-compiled `mlx.metallib` versus runtime JIT compilation. For information about device management and command encoding, see [4.2.1](). For custom user-defined kernel support, see [5.5]().

## Purpose and Scope

The Metal backend provides two distinct modes for compiling and managing GPU kernels:

1. **Pre-compiled mode** (default): Kernels are compiled during the build process into a single `mlx.metallib` binary library that ships with MLX [mlx/backend/metal/CMakeLists.txt:115-117](), [mlx/backend/metal/kernels/CMakeLists.txt:194-200]().
2. **JIT mode**: Kernels are compiled at runtime from embedded source strings, enabling dynamic template instantiation and flexibility [mlx/backend/metal/CMakeLists.txt:38-39](), [mlx/backend/metal/jit_kernels.cpp:45-86]().

This system balances compilation time, binary size, and runtime flexibility through the `MLX_METAL_JIT` CMake flag [mlx/backend/metal/CMakeLists.txt:38-38](). The kernel management layer abstracts these modes behind a unified interface (`kernels.h`), allowing the same primitive implementations to work in either mode [mlx/backend/metal/kernels.h:1-270]().

Sources:
- [mlx/backend/metal/CMakeLists.txt:38-117]()
- [mlx/backend/metal/kernels/CMakeLists.txt:194-200]()
- [mlx/backend/metal/kernels.h:1-270]()

---

## Compilation Modes Overview

The Metal backend supports two mutually exclusive compilation strategies controlled by the `MLX_METAL_JIT` CMake option [mlx/backend/metal/CMakeLists.txt:38-38]().

### Compilation Mode Architecture

```mermaid
graph TB
    title "Compilation Mode Architecture"
    CMakeConfig["CMake Configuration<br/>MLX_METAL_JIT flag"]
    
    subgraph PrecompiledMode ["Pre-compiled Mode (Default)"]
        MetalSrc["Metal Kernel Sources<br/>*.metal files"]
        MetalCompile["xcrun metal compiler<br/>Compile to .air"]
        AirFiles["Intermediate .air files"]
        Metallib["xcrun metallib<br/>Link to mlx.metallib"]
        FinalLib["mlx.metallib<br/>Binary kernel library"]
        NoJitImpl["nojit_kernels.cpp<br/>Simple kernel lookup"]
    end
    
    subgraph JITMode ["JIT Mode (MLX_METAL_JIT=ON)"]
        Headers["Metal Header Files<br/>*.h files"]
        Preprocess["make_compiled_preamble.sh<br/>C preprocessor"]
        Embed["Embedded Source Strings<br/>jit/*.cpp files"]
        JitSrc["jit_kernels.cpp<br/>Runtime compilation"]
        Runtime["Runtime Metal Compiler<br/>newLibraryWithSource"]
    end
    
    CMakeConfig -->|"OFF"| MetalSrc
    CMakeConfig -->|"ON"| Headers
    
    MetalSrc --> MetalCompile
    MetalCompile --> AirFiles
    AirFiles --> Metallib
    Metallib --> FinalLib
    FinalLib --> NoJitImpl
    
    Headers --> Preprocess
    Preprocess --> Embed
    Embed --> JitSrc
    JitSrc --> Runtime
    
    style CMakeConfig stroke-dasharray: 5 5
```

### Mode Comparison

| Aspect | Pre-compiled Mode (`MLX_METAL_JIT=OFF`) | JIT Mode (`MLX_METAL_JIT=ON`) |
| :--- | :--- | :--- |
| **Build Time** | Slower (compiles all kernels via `build_kernel`) [mlx/backend/metal/kernels/CMakeLists.txt:41-48]() | Faster (only preprocesses headers via `make_jit_source`) [mlx/backend/metal/CMakeLists.txt:1-22]() |
| **Binary Size** | Larger (`mlx.metallib` binary library) [mlx/backend/metal/kernels/CMakeLists.txt:194-200]() | Smaller (embedded source strings) [mlx/backend/metal/CMakeLists.txt:1-22]() |
| **Startup** | Fast (pre-compiled pipelines ready to load) | Slower (first-use JIT latency via `jit_kernels.cpp`) [mlx/backend/metal/jit_kernels.cpp:45-86]() |
| **Flexibility** | Fixed at build time | Dynamic template instantiation for custom types [mlx/backend/metal/jit_kernels.cpp:45-86]() |

Sources:
- [mlx/backend/metal/CMakeLists.txt:38-117]()
- [mlx/backend/metal/kernels/CMakeLists.txt:41-48]()
- [mlx/backend/metal/kernels/CMakeLists.txt:194-200]()
- [mlx/backend/metal/jit_kernels.cpp:45-86]()

---

## Build System Configuration

### Pre-compiled Kernel Build Process

The pre-compiled mode uses CMake to orchestrate kernel compilation through Apple's Metal toolchain via the `build_kernel_base` and `build_kernel` functions [mlx/backend/metal/kernels/CMakeLists.txt:12-48]().

```mermaid
graph LR
    title "Pre-compiled Kernel Build Pipeline"
    subgraph build_kernel ["build_kernel Function"]
        FuncInput["Kernel source file<br/>e.g. gemv.metal"]
        XcrunMetal["xcrun -sdk macosx metal<br/>Metal compiler flags"]
        AirOutput[".air intermediate<br/>Apple IR format"]
    end
    
    subgraph KernelTargets ["Kernel Targets"]
        Basic["Basic Kernels<br/>arg_reduce, conv, rms_norm"]
        Optional["Optional Kernels<br/>binary, copy, reduce"]
        Steel["Steel GEMM/Conv<br/>steel_gemm_fused"]
    end
    
    MetallibCmd["xcrun metallib<br/>Link all .air files"]
    FinalLib["mlx.metallib<br/>Installed binary library"]
    
    FuncInput --> XcrunMetal
    XcrunMetal --> AirOutput
    Basic --> MetallibCmd
    Optional --> MetallibCmd
    Steel --> MetallibCmd
    AirOutput --> MetallibCmd
    MetallibCmd --> FinalLib
```

The `build_kernel_base` function applies compile flags such as `-x metal`, `-Wall`, `-Wextra`, and `-fno-fast-math`, and conditionally adds `-gline-tables-only` or `-fmetal-enable-logging` if debug flags are enabled [mlx/backend/metal/kernels/CMakeLists.txt:12-27]().

### JIT Source Preparation

In JIT mode, the `make_jit_source` function executes `make_compiled_preamble.sh` to preprocess Metal headers and embed them as C++ string functions within `mlx::core::metal` [mlx/backend/metal/CMakeLists.txt:1-22](), [mlx/backend/metal/make_compiled_preamble.sh:131-141]().

```mermaid
graph TB
    title "JIT Source Preparation Pipeline"
    Header["Metal Header File<br/>kernels/indexing/indexing.h"]
    Script["make_compiled_preamble.sh<br/>Bash script"]
    CppCompiler["C Preprocessor<br/>metal -E -P -CC"]
    Output["jit/indexing/gather.cpp<br/>Generated C++ source"]
    
    Header --> Script
    Script --> CppCompiler
    CppCompiler --> Output
```

Sources:
- [mlx/backend/metal/kernels/CMakeLists.txt:12-48]()
- [mlx/backend/metal/CMakeLists.txt:161]()
- [mlx/backend/metal/CMakeLists.txt:1-22]()
- [mlx/backend/metal/make_compiled_preamble.sh:1-141]()

---

## Kernel Library Management and Retrieval

The `metal::Device` class manages Metal libraries and compute pipeline states. Depending on whether `MLX_METAL_JIT` is enabled, kernel resolution delegates to either `jit_kernels.cpp` or `nojit_kernels.cpp` [mlx/backend/metal/jit_kernels.cpp:45-86](), [mlx/backend/metal/nojit_kernels.cpp:9-24]().

### Kernel Retrieval Architecture

```mermaid
graph LR
    title "Kernel Retrieval Architecture"
    subgraph CodeEntitySpace ["Code Entity Space"]
        DeviceClass["metal::Device"]
        JitImpl["jit_kernels.cpp"]
        NoJitImpl["nojit_kernels.cpp"]
        GetUnary["get_unary_kernel()"]
        GetLib["Device::get_library()"]
        GetKernel["Device::get_kernel()"]
    end

    GetUnary -->|"JIT Mode"| JitImpl
    GetUnary -->|"No JIT Mode"| NoJitImpl
    
    JitImpl -->|"Calls"| GetLib
    NoJitImpl -->|"Calls"| GetKernel
    GetLib -->|"Compiles/Caches"| DeviceClass
    GetKernel -->|"Retrieves from metallib"| DeviceClass
```

Sources:
- [mlx/backend/metal/jit_kernels.cpp:45-86]()
- [mlx/backend/metal/nojit_kernels.cpp:9-24]()
- [mlx/backend/metal/kernels.h:12-29]()

---

## JIT Kernel Compilation Pipeline

When JIT mode is active, individual getter functions dynamically assemble source code before compilation via `Device::get_library()` and `Device::get_kernel()` [mlx/backend/metal/jit_kernels.cpp:45-86]().

1. **Utility Preamble**: Common helper functions and type definitions are fetched via `metal::utils()` [mlx/backend/metal/jit_kernels.cpp:49-50](), [mlx/backend/metal/jit/includes.h:5-7]().
2. **Operation Definitions**: Specific header contents like `metal::unary_ops()` or `metal::binary_ops()` are concatenated [mlx/backend/metal/jit_kernels.cpp:69-70]().
3. **Template Instantiation**: The function `get_template_definition` generates explicit kernel instantiations parameterized by input/output types and specific scalar or vector operations [mlx/backend/metal/jit_kernels.cpp:52-54](), [mlx/backend/metal/jit_kernels.cpp:71-82]().

Sources:
- [mlx/backend/metal/jit_kernels.cpp:45-86]()
- [mlx/backend/metal/jit/includes.h:1-62]()

---

## Kernel Categories and Specialization

The Metal backend organizes kernels into specialized families defined in `kernels.h` and implemented across both pre-compiled and JIT compilation paths:

| Kernel Category | Getter Function Signature Example | Key Operations / Variants |
| :--- | :--- | :--- |
| **Unary** | `get_unary_kernel()` [mlx/backend/metal/kernels.h:17-22]() | Elementwise math (`v_`, `vn_`, `v2_`, `gn1_`, `gn4large_`) [mlx/backend/metal/jit_kernels.cpp:59-86]() |
| **Binary** | `get_binary_kernel()` [mlx/backend/metal/kernels.h:24-29]() | Elementwise binary ops (`ss_`, `vs_`, `sv_`, `vv_`, `g1_` etc.) [mlx/backend/metal/jit_kernels.cpp:138-153]() |
| **Ternary** | `get_ternaly_kernel()` [mlx/backend/metal/kernels.h:38-42]() | Where/select operations (`v2_`, `sv2_`, `vs2_`) [mlx/backend/metal/jit_kernels.cpp:171-193]() |
| **Reduction** | `get_reduce_kernel()` [mlx/backend/metal/kernels.h:105-115]() | Row/column/all reductions with atomic updates [mlx/backend/metal/kernels/CMakeLists.txt:131-138]() |
| **Steel GEMM** | `get_steel_gemm_fused_kernel()` [mlx/backend/metal/kernels.h:117-129]() | Tiled block matrix multiplication (`bm`, `bn`, `bk`, `wm`, `wn`) |
| **Convolution** | `get_steel_conv_kernel()` [mlx/backend/metal/kernels.h:198-208]() | 2D and 3D accelerated convolutions [mlx/backend/metal/kernels/CMakeLists.txt:149-151]() |

Sources:
- [mlx/backend/metal/kernels.h:12-270]()
- [mlx/backend/metal/jit_kernels.cpp:45-305]()
- [mlx/backend/metal/kernels/CMakeLists.txt:50-187]()

---

## Library Loading Strategies

When running in pre-compiled mode, the Metal backend locates `mlx.metallib` using a prioritized search sequence implemented in device initialization [mlx/backend/metal/device.cpp:164-218]().

1. **Override Path**: Checks if an explicit library path was set via `set_metallib_path`.
2. **Colocated Directory**: Searches adjacent to the current loaded library or binary executable.
3. **Resources Directory**: Looks inside application bundle `Resources`.
4. **SwiftPM Bundle**: Resolves within Apple Swift Package Manager asset directories.
5. **Compile-Time Default**: Falls back to the absolute `METAL_PATH` defined during CMake configuration [mlx/backend/metal/CMakeLists.txt:160-161]().

Sources:
- [mlx/backend/metal/CMakeLists.txt:160-161]()
- [mlx/backend/metal/device.cpp:164-218]()

---

