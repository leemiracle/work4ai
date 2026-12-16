# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [python_bindings/src/halide/halide_/PyEnums.cpp](python_bindings/src/halide/halide_/PyEnums.cpp)
- [src/AllocationBoundsInference.cpp](src/AllocationBoundsInference.cpp)
- [src/Bounds.cpp](src/Bounds.cpp)
- [src/Bounds.h](src/Bounds.h)
- [src/BoundsInference.cpp](src/BoundsInference.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Func.cpp](src/Func.cpp)
- [src/Func.h](src/Func.h)
- [src/Function.cpp](src/Function.cpp)
- [src/Function.h](src/Function.h)
- [src/LLVM_Runtime_Linker.cpp](src/LLVM_Runtime_Linker.cpp)
- [src/Lower.cpp](src/Lower.cpp)
- [src/Pipeline.cpp](src/Pipeline.cpp)
- [src/Pipeline.h](src/Pipeline.h)
- [src/Schedule.cpp](src/Schedule.cpp)
- [src/Schedule.h](src/Schedule.h)
- [src/ScheduleFunctions.cpp](src/ScheduleFunctions.cpp)
- [src/StorageFlattening.cpp](src/StorageFlattening.cpp)
- [src/Target.cpp](src/Target.cpp)
- [src/Target.h](src/Target.h)
- [src/WrapCalls.cpp](src/WrapCalls.cpp)
- [src/WrapCalls.h](src/WrapCalls.h)
- [src/runtime/HalideRuntime.h](src/runtime/HalideRuntime.h)
- [test/correctness/bounds_query_respects_specialize_fail.cpp](test/correctness/bounds_query_respects_specialize_fail.cpp)

</details>



## Purpose and Scope

Halide is a domain-specific language (DSL) and compiler for image processing and array computations. This overview document describes the high-level architecture of the Halide compiler system, its major components, and how they interact to transform user-defined algorithms into optimized machine code.

This page covers:
- The layered architecture from user API to runtime execution
- Core abstractions: `Func`, `Schedule`, `Pipeline`
- Compilation flow from algorithm definition to executable code
- Code generation backends and runtime system

For detailed information about specific subsystems:
- Build system configuration: [Build System and Configuration](#2)
- Frontend API details: [Frontend API](#3)
- Compilation pipeline internals: [Compilation Pipeline](#4)
- IR optimization: [IR System and Optimization](#5)
- Code generation: [Code Generation](#6)
- Runtime system: [Runtime System](#7)
- Execution models: [Execution Models](#8)

Sources: [src/Func.h:1-30](), [src/Pipeline.h:1-10](), [src/Lower.cpp:1-10]()

---

## System Architecture

Halide's architecture consists of five primary layers that transform high-level algorithm specifications into optimized executable code:

```mermaid
graph TB
    subgraph API["User-Facing API Layer"]
        FUNC["Func<br/>src/Func.h<br/>Algorithm definition"]
        GEN["Generator<br/>src/Generator.h<br/>Parameterized pipelines"]
        BUF["Buffer<br/>src/Buffer.h<br/>Memory management"]
    end
    
    subgraph FRONT["Compiler Front-End"]
        SCHED["ScheduleFunctions<br/>src/ScheduleFunctions.cpp<br/>Loop nest construction"]
        BOUNDS["BoundsInference<br/>src/BoundsInference.cpp<br/>Memory access analysis"]
        LOWER["Lower<br/>src/Lower.cpp<br/>50+ transformation passes"]
    end
    
    subgraph OPT["IR Optimization"]
        SIMPLIFY["Simplify<br/>src/Simplify.cpp<br/>Pattern-based rewrites"]
        VECTOR["VectorizeLoops<br/>src/VectorizeLoops.cpp<br/>SIMD generation"]
        FLATTEN["StorageFlattening<br/>src/StorageFlattening.cpp<br/>Memory layout"]
    end
    
    subgraph CODEGEN["Code Generation"]
        LLVM["CodeGen_LLVM<br/>src/CodeGen_LLVM.cpp<br/>LLVM IR generation"]
        X86["CodeGen_X86<br/>Intrinsics: SSE/AVX"]
        ARM["CodeGen_ARM<br/>Intrinsics: NEON/SVE"]
        GPU["GPU Backends<br/>PTX/OpenCL/Metal/Vulkan"]
    end
    
    subgraph RT["Runtime System"]
        RTCORE["Runtime Core<br/>src/runtime/<br/>Threading/Memory/Tracing"]
        RTDEV["Device Interface<br/>halide_device_interface_t<br/>GPU abstraction"]
        RTBUF["halide_buffer_t<br/>src/runtime/HalideRuntime.h<br/>Buffer descriptor"]
    end
    
    FUNC --> SCHED
    GEN --> SCHED
    SCHED --> BOUNDS
    BOUNDS --> LOWER
    LOWER --> SIMPLIFY
    LOWER --> VECTOR
    LOWER --> FLATTEN
    SIMPLIFY --> LLVM
    VECTOR --> LLVM
    FLATTEN --> LLVM
    LLVM --> X86
    LLVM --> ARM
    LLVM --> GPU
    X86 --> RTCORE
    ARM --> RTCORE
    GPU --> RTDEV
    RTCORE --> RTBUF
    RTDEV --> RTBUF
    BUF -.wraps.-> RTBUF
```

**Layer Descriptions:**

1. **User-Facing API Layer**: Provides C++ classes for algorithm definition (`Func`), build-time pipeline parameterization (`Generator`), and memory management (`Buffer<T>`).

2. **Compiler Front-End**: Processes scheduling directives, infers memory bounds, and applies transformation passes to lower high-level constructs into executable IR.

3. **IR Optimization**: Performs target-independent optimizations including algebraic simplification, vectorization, and memory layout transformations.

4. **Code Generation**: Translates optimized IR to target-specific code through LLVM or direct code generation for GPU shaders.

5. **Runtime System**: Provides runtime support for memory allocation, threading, GPU device management, and buffer marshaling.

Sources: [src/Func.h:1-814](), [src/Pipeline.h:1-68](), [src/Lower.cpp:85-145](), [src/ScheduleFunctions.cpp:1-40](), [src/BoundsInference.cpp:1-27](), [src/CodeGen_LLVM.cpp:1-50](), [src/runtime/HalideRuntime.h:1-160]()

---

## Core Abstractions

### Func: Algorithm Definition

The `Func` class ([src/Func.h:65-814]()) is the primary user-facing abstraction for defining image processing algorithms. A `Func` represents a multi-dimensional function that maps coordinates to values.

**Key operations:**
- **Pure definition**: `f(x, y) = expr` defines initial values
- **Update definition**: `f(x, y) += expr` defines reductions/scans
- **Scheduling**: `.compute_at()`, `.parallel()`, `.vectorize()` specify execution strategy

```mermaid
graph LR
    FUNCAPI["Func API"]
    FUNCREF["FuncRef<br/>operator() returns"]
    FUNCTION["Function<br/>Internal::Function<br/>src/Function.h"]
    DEFINITION["Definition<br/>src/Definition.h<br/>args + values + schedule"]
    
    FUNCAPI -->|"contains"| FUNCTION
    FUNCAPI -->|"operator()"| FUNCREF
    FUNCREF -->|"operator="| DEFINITION
    FUNCTION -->|"has"| DEFINITION
    DEFINITION -->|"init_def"| FUNCTION
    DEFINITION -->|"updates[]"| FUNCTION
```

A `Func` wraps an `Internal::Function` ([src/Function.h:39-240]()) which contains:
- `Definition init_def` - pure definition
- `vector<Definition> updates` - update definitions  
- `FuncSchedule func_schedule` - scheduling directives

Sources: [src/Func.h:65-105](), [src/Func.cpp:65-94](), [src/Function.h:39-100]()

### Schedule: Execution Strategy

Scheduling in Halide separates algorithm from execution strategy. The `Stage` class ([src/Func.h:70-538]()) provides methods to control:

**Loop transformations:**
- `split(old, outer, inner, factor)` - split dimension
- `fuse(inner, outer, fused)` - merge dimensions
- `reorder(vars...)` - change loop order
- `tile(x, y, xo, yo, xi, yi, xf, yf)` - 2D tiling

**Parallelization:**
- `parallel(var)` - OpenMP-style parallelism
- `vectorize(var)` - SIMD vectorization
- `gpu_blocks(var)` / `gpu_threads(var)` - GPU mapping

**Memory locality:**
- `compute_at(func, var)` - fuse computation with consumer
- `store_at(func, var)` - control allocation scope

These scheduling directives are recorded in `StageSchedule` ([src/Schedule.h:1-10]()) and later processed by `schedule_functions()` ([src/ScheduleFunctions.cpp:183-330]()).

Sources: [src/Func.h:343-538](), [src/Schedule.h:1-500](), [src/ScheduleFunctions.cpp:183-330]()

### Pipeline: Compilation Unit

The `Pipeline` class ([src/Pipeline.h:70-400]()) represents a complete Halide program with one or more output `Func`s. It provides:

**Compilation methods:**
- `compile_jit(target)` - JIT compilation via LLVM ORC
- `compile_to_module(args, name, target)` - AOT module generation
- `compile_to_static_library(filename, args, target)` - static library output
- `compile_to_file(filename, args, target)` - multiple output formats

**Execution methods:**
- `realize(sizes...)` - JIT execute and return `Realization`
- `infer_input_bounds(sizes...)` - determine required input regions

A `Pipeline` internally uses `PipelineContents` ([src/Pipeline.cpp:110-148]()) which caches:
- `Module module` - lowered IR representation
- `JITCache jit_cache` - compiled JIT code
- `vector<Function> outputs` - output functions
- `vector<InferredArgument> inferred_args` - automatically determined parameters

Sources: [src/Pipeline.h:70-400](), [src/Pipeline.cpp:110-175]()

---

## Compilation Flow

The compilation process transforms user-defined `Func`s through multiple phases to generate optimized code:

```mermaid
graph TD
    USER["User Code<br/>Func definitions"]
    
    USER --> DEEP["deep_copy()<br/>src/Function.cpp<br/>Clone function graph"]
    
    DEEP --> SCHEDULE["schedule_functions()<br/>src/ScheduleFunctions.cpp<br/>Build loop nests"]
    
    SCHEDULE --> BOUNDS["bounds_inference()<br/>src/BoundsInference.cpp<br/>Compute required/provided regions"]
    
    BOUNDS --> ALLOC["allocation_bounds_inference()<br/>src/AllocationBoundsInference.cpp<br/>Determine buffer sizes"]
    
    ALLOC --> STORAGE["storage_flattening()<br/>src/StorageFlattening.cpp<br/>Multi-dim to linear indexing"]
    
    STORAGE --> VECTORIZE["vectorize_loops()<br/>src/VectorizeLoops.cpp<br/>Scalar to vector conversion"]
    
    VECTORIZE --> SIMPLIFY["simplify()<br/>src/Simplify.cpp<br/>Algebraic rewrites"]
    
    SIMPLIFY --> CODEGEN["Code Generation<br/>CodeGen_LLVM or<br/>CodeGen_C or<br/>CodeGen_GPU_Dev"]
    
    CODEGEN --> MODULE["Module<br/>src/Module.h<br/>Contains LoweredFunc"]
    
    MODULE --> JIT["JIT: LLVM ORC"]
    MODULE --> AOT["AOT: Object file/Static lib"]
```

**Key phases:**

1. **Deep Copy** ([src/Function.cpp:700-900]()): Creates independent copy of function graph to allow specialization per pipeline.

2. **Schedule Functions** ([src/ScheduleFunctions.cpp:183-330]()): Applies scheduling directives to build nested loop structure. Generates `For`, `Block`, and `Provide` IR nodes.

3. **Bounds Inference** ([src/BoundsInference.cpp:1-50]()): Computes `boxes_required` (what each function reads) and `boxes_provided` (what each function writes) through dataflow analysis.

4. **Allocation Bounds Inference** ([src/AllocationBoundsInference.cpp:1-30]()): Determines minimum/maximum bounds for allocations based on access patterns.

5. **Storage Flattening** ([src/StorageFlattening.cpp:1-60]()): Converts multi-dimensional indexing `f(x, y)` to linear buffer accesses `f.buffer[y * stride + x]`.

6. **Vectorize Loops** ([src/VectorizeLoops.cpp:1-50]()): Replaces scalar operations with vector operations, handling tail cases through predication or loop peeling.

7. **Simplify** ([src/Simplify.cpp:1-50]()): Performs algebraic simplification, constant folding, and dead code elimination using pattern matching.

8. **Code Generation**: Translates IR to target-specific code via `CodeGen_LLVM` or specialized backends.

The complete lowering pipeline is implemented in `lower_impl()` ([src/Lower.cpp:137-450]()) which orchestrates 50+ transformation passes.

Sources: [src/Lower.cpp:137-450](), [src/ScheduleFunctions.cpp:183-330](), [src/BoundsInference.cpp:1-100](), [src/AllocationBoundsInference.cpp:1-50](), [src/StorageFlattening.cpp:1-80](), [src/Simplify.cpp:1-100]()

---

## Target Architecture System

The `Target` struct ([src/Target.h:19-150]()) specifies the compilation target and controls code generation:

| Component | Type | Purpose |
|-----------|------|---------|
| `os` | `Target::OS` | Operating system: Linux, Windows, OSX, Android, etc. |
| `arch` | `Target::Arch` | CPU architecture: X86, ARM, Hexagon, RISCV, WebAssembly |
| `bits` | `int` | Pointer width: 32 or 64 bits |
| `vector_bits` | `int` | Vector register width (0 = auto) |
| `processor_tune` | `Target::Processor` | CPU tuning: ZnVer4, K8_SSE3, etc. |
| `features` | `bitset` | Feature flags: AVX512, CUDA, OpenCL, Metal, etc. |

**Target detection:**

```cpp
Target get_host_target();        // Auto-detect current host
Target get_target_from_environment(); // Parse HL_TARGET env var
Target get_jit_target_from_environment(); // Parse HL_JIT_TARGET env var
```

Target information flows through the compilation pipeline to control:
- Which LLVM backend to use (`CodeGen_X86`, `CodeGen_ARM`, etc.)
- Which intrinsics are available (SSE4.1, AVX2, NEON, HVX)
- Whether to generate GPU kernels (CUDA, OpenCL, Metal)
- Runtime library variants to link

The `calculate_host_target()` function ([src/Target.cpp:220-400]()) uses CPU feature detection via CPUID (x86) or auxiliary vectors (ARM) to determine available instruction sets.

Sources: [src/Target.h:19-150](), [src/Target.cpp:220-400]()

---

## Code Generation Backends

Halide supports multiple code generation backends, each inheriting from a common base:

```mermaid
graph TB
    BASE["CodeGen_LLVM<br/>src/CodeGen_LLVM.h<br/>IR to LLVM translation"]
    
    X86["CodeGen_X86<br/>src/CodeGen_X86.cpp"]
    ARM["CodeGen_ARM<br/>src/CodeGen_ARM.cpp"]
    HEX["CodeGen_Hexagon<br/>src/CodeGen_Hexagon.cpp"]
    WASM["CodeGen_WebAssembly<br/>src/CodeGen_WebAssembly.cpp"]
    
    GPUDEV["CodeGen_GPU_Dev<br/>src/CodeGen_GPU_Dev.h<br/>GPU device interface"]
    PTX["CodeGen_PTX_Dev<br/>src/CodeGen_PTX_Dev.cpp<br/>CUDA PTX"]
    OCL["CodeGen_OpenCL_Dev<br/>src/CodeGen_OpenCL_Dev.cpp<br/>OpenCL C"]
    MTL["CodeGen_Metal_Dev<br/>src/CodeGen_Metal_Dev.cpp<br/>Metal Shading Language"]
    VK["CodeGen_Vulkan_Dev<br/>src/CodeGen_Vulkan_Dev.cpp<br/>SPIR-V binary"]
    
    CGENC["CodeGen_C<br/>src/CodeGen_C.cpp<br/>C++ source output"]
    
    BASE --> X86
    BASE --> ARM
    BASE --> HEX
    BASE --> WASM
    
    GPUDEV --> PTX
    GPUDEV --> OCL
    GPUDEV --> MTL
    GPUDEV --> VK
    
    X86 -.intrinsics.-> INTRIN["SSE41/AVX/AVX2/AVX512<br/>FMA3/FMA4"]
    ARM -.intrinsics.-> INTRIN2["NEON/SVE/SVE2<br/>Dot Product/FP16"]
    HEX -.intrinsics.-> INTRIN3["HVX 128/64<br/>vrmpy/vlut"]
```

**LLVM-based CPU backends** ([src/CodeGen_LLVM.cpp:1-100]()):
- Translate Halide IR to LLVM IR
- Use LLVM's instruction selection for basic operations
- Explicitly generate architecture-specific intrinsics for:
  - Widening operations: `i16 * i16 -> i32`
  - Saturating arithmetic: `saturating_add`, `saturating_sub`
  - Special functions: `halving_add`, `rounding_shift_right`

**GPU device code generators**:
- `CodeGen_PTX_Dev` ([src/CodeGen_PTX_Dev.cpp:1-50]()): Generates PTX assembly for NVIDIA GPUs
- `CodeGen_OpenCL_Dev` ([src/CodeGen_OpenCL_Dev.cpp:1-50]()): Generates OpenCL C kernel source
- `CodeGen_Metal_Dev` ([src/CodeGen_Metal_Dev.cpp:1-50]()): Generates Metal Shading Language
- `CodeGen_Vulkan_Dev` ([src/CodeGen_Vulkan_Dev.cpp:1-50]()): Directly emits SPIR-V binary via `spirv::SpirvIR`

**C++ backend** ([src/CodeGen_C.cpp:1-50]()):
- Generates readable C++ source code
- Useful for debugging, portability, and integration
- Supports host code and GPU kernel generation

Sources: [src/CodeGen_LLVM.h:1-50](), [src/CodeGen_X86.cpp:1-50](), [src/CodeGen_ARM.cpp:1-50](), [src/CodeGen_GPU_Dev.h:1-50](), [src/CodeGen_C.h:1-50]()

---

## Runtime System

The Halide runtime provides C APIs for memory management, threading, device execution, and debugging:

```mermaid
graph TB
    API["HalideRuntime.h<br/>src/runtime/HalideRuntime.h<br/>C API declarations"]
    
    CORE["Core Runtime"]
    MALLOC["halide_malloc/halide_free<br/>Memory allocation"]
    THREAD["halide_do_par_for<br/>Parallel task execution"]
    TRACE["halide_trace<br/>Performance profiling"]
    ERROR["halide_error<br/>Error reporting"]
    
    DEVIF["halide_device_interface_t<br/>Generic device operations"]
    DEVMALLOC["device_malloc/device_free"]
    DEVCOPY["copy_to_host/copy_to_device"]
    
    GPU["GPU Implementations"]
    CUDA["CUDA Runtime<br/>src/runtime/cuda.cpp"]
    OPENCL["OpenCL Runtime<br/>src/runtime/opencl.cpp"]
    METAL["Metal Runtime<br/>src/runtime/metal.cpp"]
    
    BUFFER["halide_buffer_t<br/>Buffer descriptor<br/>{host, device, dimensions, type}"]
    
    API --> CORE
    CORE --> MALLOC
    CORE --> THREAD
    CORE --> TRACE
    CORE --> ERROR
    
    API --> DEVIF
    DEVIF --> DEVMALLOC
    DEVIF --> DEVCOPY
    
    DEVIF --> GPU
    GPU --> CUDA
    GPU --> OPENCL
    GPU --> METAL
    
    API --> BUFFER
```

**Core runtime functions:**

| Function | Purpose | Default Implementation |
|----------|---------|------------------------|
| `halide_malloc(size)` | Allocate aligned memory | 64-byte alignment, 8-byte guards |
| `halide_free(ptr)` | Free memory | Release with guards check |
| `halide_do_par_for(task, min, size)` | Execute parallel tasks | Thread pool with work stealing |
| `halide_trace(event, id, coords, value)` | Record trace event | Write binary trace file |
| `halide_error(msg)` | Report runtime error | Print to stderr, call abort() |

All runtime functions can be overridden by defining custom implementations or using `halide_set_custom_*()` functions ([src/runtime/HalideRuntime.h:170-240]()).

**Device interface abstraction:**

`halide_device_interface_t` ([src/runtime/HalideRuntime.h:600-700]()) provides a unified API for GPU execution:
- `device_malloc` - allocate device memory
- `device_free` - release device memory  
- `copy_to_device` - host → device transfer
- `copy_to_host` - device → host transfer
- `device_sync` - synchronize device execution

Each GPU backend implements this interface ([src/runtime/cuda.cpp:1-50](), [src/runtime/opencl.cpp:1-50](), [src/runtime/metal.cpp:1-50]()).

**Buffer descriptor:**

`halide_buffer_t` ([src/runtime/HalideRuntime.h:500-600]()) describes buffer layout:
```c
struct halide_buffer_t {
    uint64_t device;                    // Device memory handle
    const halide_device_interface_t *device_interface;
    uint8_t *host;                      // Host memory pointer
    uint64_t flags;                     // Status flags
    halide_type_t type;                 // Element type
    int32_t dimensions;                 // Number of dimensions
    halide_dimension_t *dim;            // Per-dimension metadata
};
```

Sources: [src/runtime/HalideRuntime.h:1-700](), [src/runtime/cuda.cpp:1-50](), [src/runtime/opencl.cpp:1-50](), [src/DeviceInterface.h:1-50]()

---

## Execution Models

Halide supports two execution models: Just-In-Time (JIT) compilation for interactive development and Ahead-Of-Time (AOT) compilation for deployment:

### JIT Compilation

**Entry points:**
- `Buffer::realize()` ([src/Pipeline.cpp:500-600]())
- `Func::realize()` ([src/Func.cpp:2000-2100]())
- `Pipeline::realize()` ([src/Pipeline.cpp:600-700]())

**Compilation flow:**
1. `Pipeline::compile_jit(target)` ([src/Pipeline.cpp:300-400]())
2. `lower()` to produce `Module` ([src/Lower.cpp:137-450]())
3. `JITModule::compile_module()` ([src/JITModule.cpp:100-200]())
4. LLVM ORC JIT (`LLJIT::addIRModule`)
5. Symbol resolution via `HalideJITMemoryManager`
6. Link with `JITSharedRuntime` for runtime functions
7. Execute via function pointer

JIT compilation caches compiled code in `PipelineContents::jit_cache` to avoid recompilation.

### AOT Compilation

**Entry points:**
- `Pipeline::compile_to_static_library(filename, args, target)` ([src/Pipeline.cpp:800-900]())
- `Pipeline::compile_to_object(filename, args, target)` ([src/Pipeline.cpp:900-1000]())
- `Pipeline::compile_to_c(filename, args, target)` ([src/Pipeline.cpp:1000-1100]())
- `Pipeline::compile_to_file(filename, args, outputs, target)` ([src/Pipeline.cpp:1100-1200]())

**Output formats:**

| Format | Extension | Purpose |
|--------|-----------|---------|
| `object` | `.o` | Relocatable object file |
| `static_library` | `.a` (Unix) / `.lib` (Windows) | Archive of object files |
| `c_header` | `.h` | Function declarations |
| `c_source` | `.cpp` | C++ implementation |
| `assembly` | `.s` | Assembly listing |
| `bitcode` | `.bc` | LLVM bitcode |
| `llvm_assembly` | `.ll` | LLVM IR text |

**Generated code interface:**

AOT-compiled pipelines export a C function:
```c
int pipeline_name(struct halide_buffer_t *input,
                  struct halide_buffer_t *output,
                  ...);
```

The generated header includes buffer creation helpers and metadata:
```c
struct halide_filter_metadata_t *pipeline_name_metadata();
```

AOT compilation is orchestrated by `compile_standalone_runtime()` and `compile_multitarget()` for generating multiple architecture variants ([src/Pipeline.cpp:1200-1500]()).

Sources: [src/Pipeline.cpp:300-1500](), [src/JITModule.h:1-100](), [src/JITModule.cpp:100-300](), [src/LLVM_Output.cpp:1-100]()

---

## Build System

Halide uses CMake as its primary build system, with legacy Makefile support:

**CMake configuration** ([src/CMakeLists.txt:1-100]()):
- `add_library(Halide)` - main compiler library
- `add_subdirectory(runtime)` - runtime compilation
- `add_halide_library()` - helper for generator builds
- `add_halide_generator()` - define generator executable

**Key build products:**
- `libHalide.so` / `libHalide.dylib` / `Halide.dll` - compiler library
- `Halide.h` - monolithic header (generated by `build_halide_h`)
- Runtime modules: compiled as bitcode and embedded via `binary2cpp`

**Runtime module compilation:**

Runtime components are compiled to LLVM bitcode for multiple targets ([src/runtime/CMakeLists.txt:1-100]()):
- 32-bit and 64-bit variants
- Debug and release builds
- Architecture-specific variants (x86, ARM, Hexagon)

The compiled bitcode is linked into `libHalide` via `LLVM_Runtime_Linker` ([src/LLVM_Runtime_Linker.cpp:1-100]()) which provides `get_initmod_*()` functions to retrieve embedded modules.

**Target detection:**

The build system detects:
- LLVM components available: `x86`, `arm`, `nvptx`, `hexagon`, etc.
- Feature support: `WITH_OPENCL`, `WITH_CUDA`, `WITH_METAL`
- Optional dependencies: `flatbuffers`, `wabt`, `V8`

Enabled features control which backends are compiled via preprocessor definitions ([src/CMakeLists.txt:500-525]()).

Sources: [src/CMakeLists.txt:1-700](), [Makefile:1-100](), [src/LLVM_Runtime_Linker.cpp:1-150]()

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [apps/CMakeLists.txt](apps/CMakeLists.txt)
- [apps/cuda_mat_mul/CMakeLists.txt](apps/cuda_mat_mul/CMakeLists.txt)
- [apps/hannk/cmake/superbuild/CMakeLists.txt](apps/hannk/cmake/superbuild/CMakeLists.txt)
- [cmake/BundleStatic.cmake](cmake/BundleStatic.cmake)
- [cmake/FindNodeJS.cmake](cmake/FindNodeJS.cmake)
- [cmake/FindV8.cmake](cmake/FindV8.cmake)
- [cmake/HalideGeneratorHelpers.cmake](cmake/HalideGeneratorHelpers.cmake)
- [cmake/HalideTargetHelpers.cmake](cmake/HalideTargetHelpers.cmake)
- [packaging/CMakeLists.txt](packaging/CMakeLists.txt)
- [python_bindings/src/halide/halide_/PyEnums.cpp](python_bindings/src/halide/halide_/PyEnums.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/CodeGen_WebAssembly.cpp](src/CodeGen_WebAssembly.cpp)
- [src/LLVM_Runtime_Linker.cpp](src/LLVM_Runtime_Linker.cpp)
- [src/Lower.cpp](src/Lower.cpp)
- [src/Target.cpp](src/Target.cpp)
- [src/Target.h](src/Target.h)
- [src/WasmExecutor.cpp](src/WasmExecutor.cpp)
- [src/autoschedulers/CMakeLists.txt](src/autoschedulers/CMakeLists.txt)
- [src/runtime/CMakeLists.txt](src/runtime/CMakeLists.txt)
- [src/runtime/HalideRuntime.h](src/runtime/HalideRuntime.h)
- [src/runtime/wasm_math.ll](src/runtime/wasm_math.ll)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/generator/CMakeLists.txt](test/generator/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tutorial/CMakeLists.txt](tutorial/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes Halide's build infrastructure, covering how the compiler library, runtime modules, and supporting tools are compiled and configured for different target platforms. It explains the target architecture system, runtime module compilation process, and the various build options available. For information about using Halide's CMake helpers to build user code with generators, see [CMake Build System](#2.1). For details about runtime execution, see [Runtime System](#7).

---

## Build System Overview

Halide supports two build systems: a legacy Makefile-based system and a modern CMake-based system. The CMake system is the recommended and actively maintained approach.

### Makefile Build System (Legacy)

The Makefile-based system provides rules for building `libHalide.a` (static library) and `libHalide.$(SHARED_EXT)` (shared library), along with internal tests. Key characteristics:

- Directly invokes compiler and LLVM tools
- Requires manual LLVM configuration via `llvm-config`
- Supports cross-compilation through target flags
- Used primarily for backward compatibility

```mermaid
graph TD
    MAKEFILE["Makefile"]
    LLVMCFG["llvm-config"]
    OBJECTS["Object Files<br/>(BUILD_DIR/*.o)"]
    INITMOD["Initial Modules<br/>(Runtime Components)"]
    LIBSTATIC["libHalide.a"]
    LIBSHARED["libHalide.so/dylib"]
    
    MAKEFILE --> |"queries LLVM paths"| LLVMCFG
    MAKEFILE --> |"compiles sources"| OBJECTS
    MAKEFILE --> |"compiles runtime"| INITMOD
    OBJECTS --> LIBSTATIC
    INITMOD --> LIBSTATIC
    OBJECTS --> LIBSHARED
    INITMOD --> LIBSHARED
    LLVMCFG --> |"provides flags"| OBJECTS
```

**Sources:** [Makefile:1-1200]()

### CMake Build System (Current)

The CMake system provides a modern, cross-platform build configuration with better integration into larger projects:

- Automatic dependency management through `find_package()`
- Support for both standalone and embedded builds
- Generator helpers for AOT compilation workflows
- Package configuration for downstream projects

```mermaid
graph TD
    CMAKE["CMakeLists.txt"]
    SRCCMAKE["src/CMakeLists.txt"]
    RTCMAKE["src/runtime/CMakeLists.txt"]
    HALIDE["Halide library target"]
    INITMOD["Halide::initmod"]
    RUNTIME["Halide::Runtime"]
    TOOLS["Halide tools"]
    
    CMAKE --> |"adds subdirectory"| SRCCMAKE
    SRCCMAKE --> |"defines target"| HALIDE
    SRCCMAKE --> |"adds subdirectory"| RTCMAKE
    RTCMAKE --> |"builds runtime modules"| INITMOD
    INITMOD --> |"links into"| HALIDE
    RUNTIME --> |"interface dependency"| HALIDE
    CMAKE --> |"adds subdirectory"| TOOLS
```

**Sources:** [CMakeLists.txt:1-284](), [src/CMakeLists.txt:1-703]()

---

## Target Architecture System

Halide uses a `Target` structure to describe the compilation target, including OS, architecture, bit-width, processor tuning, and feature flags. This system allows cross-compilation and fine-grained control over code generation.

### Target Structure

The `Target` class encapsulates platform information:

```mermaid
graph LR
    TARGET["Target"]
    OS["OS<br/>Linux, Windows, OSX,<br/>Android, iOS, etc."]
    ARCH["Arch<br/>X86, ARM, Hexagon,<br/>PowerPC, WebAssembly, RISCV"]
    BITS["bits<br/>32 or 64"]
    VBITS["vector_bits<br/>SIMD width override"]
    PROC["Processor<br/>ProcessorGeneric,<br/>K8, ZnVer4, etc."]
    FEATURES["Feature flags<br/>SSE41, AVX512, CUDA,<br/>OpenCL, Metal, etc."]
    
    TARGET --> OS
    TARGET --> ARCH
    TARGET --> BITS
    TARGET --> VBITS
    TARGET --> PROC
    TARGET --> FEATURES
```

**Target Triple Format:** `os-arch-bits-features`, e.g., `linux-x86-64-avx2-cuda`

**Sources:** [src/Target.h:18-227](), [src/Target.cpp:1-1200]()

### Host Target Detection

The `get_host_target()` function automatically detects the build machine's capabilities:

```mermaid
graph TD
    START["get_host_target()"]
    CACHED["Static cached Target"]
    CALCULATE["calculate_host_target()"]
    DETECT_OS["Detect OS<br/>__linux__, _WIN32, __APPLE__"]
    DETECT_ARCH["Detect Architecture<br/>__x86_64__, __arm__, __aarch64__"]
    CPUID["CPU Feature Detection<br/>cpuid, getauxval, sysctl"]
    TARGET["Target object"]
    
    START --> CACHED
    CACHED --> |"first call"| CALCULATE
    CALCULATE --> DETECT_OS
    CALCULATE --> DETECT_ARCH
    CALCULATE --> CPUID
    CPUID --> |"SSE41, AVX2, AVX512, etc."| TARGET
    DETECT_OS --> TARGET
    DETECT_ARCH --> TARGET
```

**Key Detection Functions:**
- **x86/x64:** Uses `cpuid` instruction to query CPU features ([src/Target.cpp:70-84]())
- **ARM/AArch64:** Uses `getauxval(AT_HWCAP)` on Linux, `sysctl` on macOS ([src/Target.cpp:260-310]())
- **PowerPC:** Uses `getauxval()` or `elf_aux_info()` ([src/Target.cpp:318-327]())

**Sources:** [src/Target.cpp:220-528]()

### Feature Flags

Feature flags control optional code generation capabilities. They are defined in the `Target::Feature` enum and map directly to `halide_target_feature_*` constants:

| Category | Examples | Purpose |
|----------|----------|---------|
| **SIMD Extensions** | `SSE41`, `AVX`, `AVX2`, `AVX512`, `NEON`, `SVE`, `HVX` | Enable vector instructions |
| **GPU APIs** | `CUDA`, `OpenCL`, `Metal`, `Vulkan`, `D3D12Compute`, `WebGPU` | Enable device offload |
| **Debug/Profile** | `Debug`, `Profile`, `TraceLoads`, `TraceStores` | Instrumentation |
| **ABI/Safety** | `NoAsserts`, `NoRuntime`, `UserContext`, `MSAN`, `ASAN` | Runtime behavior |

**Sources:** [src/Target.h:84-188]()

---

## Runtime Module Compilation

Halide's runtime is compiled into the compiler as embedded bitcode and binary data. This allows the compiler to link the appropriate runtime components into generated code without external dependencies.

### Runtime Components

The runtime consists of two types of modules:

1. **C++ Runtime Modules** (`.cpp` files): Platform-specific implementations compiled to bitcode
2. **LLVM Bitcode Modules** (`.ll` files): Hand-written LLVM IR for performance-critical functions

```mermaid
graph TD
    RTCPP["Runtime C++ Sources<br/>src/runtime/*.cpp"]
    RTLL["Runtime LLVM Sources<br/>src/runtime/*.ll"]
    CLANG["Clang Compiler"]
    LLVMAS["llvm-as"]
    BC32["Bitcode 32-bit<br/>debug & release"]
    BC64["Bitcode 64-bit<br/>debug & release"]
    BCLL["LLVM Bitcode"]
    BINARY2CPP["binary2cpp tool"]
    INITMOD["initmod_*.cpp<br/>C++ byte arrays"]
    HALIDELIB["libHalide"]
    
    RTCPP --> |"compile with specific flags"| CLANG
    CLANG --> BC32
    CLANG --> BC64
    RTLL --> LLVMAS
    LLVMAS --> BCLL
    BC32 --> BINARY2CPP
    BC64 --> BINARY2CPP
    BCLL --> BINARY2CPP
    BINARY2CPP --> |"generates"| INITMOD
    INITMOD --> |"links into"| HALIDELIB
```

**Sources:** [src/runtime/CMakeLists.txt:1-400](), [Makefile:949-1150]()

### Compilation Process

**Step 1: Compile Runtime C++ to Bitcode**

Runtime C++ files are compiled with special flags for multiple configurations:

- **Target Triples:** Generic 32-bit (`i386-unknown-unknown`) and 64-bit (`x86_64-unknown-unknown`)
- **Build Types:** Debug (with assertions) and Release (optimized)
- **Special Flags:** `-ffreestanding`, `-fno-exceptions`, `-fno-rtti`, `-fno-threadsafe-statics`

Example from CMake:
```
RUNTIME_CXX_FLAGS = -O3 -std=c++17 -ffreestanding -fno-blocks 
                    -fno-exceptions -fno-unwind-tables -fno-vectorize
                    -fno-threadsafe-statics -fno-rtti
```

**Step 2: Convert to C++ Arrays with binary2cpp**

The `binary2cpp` tool converts binary bitcode files into C++ source files with byte arrays:

```cpp
// Generated by binary2cpp
extern "C" unsigned char halide_internal_initmod_module_name[];
extern "C" int halide_internal_initmod_module_name_length;
```

This allows embedding runtime bitcode directly in the compiler executable.

**Sources:** [tools/CMakeLists.txt:8-9](), [src/runtime/CMakeLists.txt:137-203]()

### Runtime Linking via LLVM_Runtime_Linker

The `LLVM_Runtime_Linker` system provides access to embedded runtime modules during code generation. It uses preprocessor macros to declare module accessors:

```mermaid
graph LR
    CODEGEN["CodeGen_LLVM"]
    LINKER["get_initmod_*()"]
    INITMOD["Embedded Bitcode<br/>halide_internal_initmod_*"]
    PARSEBC["parse_bitcode_file()"]
    MODULE["llvm::Module"]
    
    CODEGEN --> |"requests module"| LINKER
    LINKER --> |"accesses"| INITMOD
    INITMOD --> PARSEBC
    PARSEBC --> MODULE
    MODULE --> |"linked into"| CODEGEN
```

**Key Macros:**
- `DECLARE_INITMOD(mod)`: Declares external symbols for a runtime module
- `DECLARE_CPP_INITMOD(mod)`: Creates getter function for 32/64-bit, debug/release variants
- `DECLARE_LL_INITMOD(mod)`: Creates getter for LLVM bitcode modules

Example module list:
- **Universal CPP:** `alignment_32`, `alignment_64`, `allocation_cache`, `cache`, `cuda`, `device_interface`, `errors`, `opencl`, `metal`, `vulkan`, `posix_threads`, `windows_threads`, etc.
- **Universal LL:** `posix_math`, `win32_math`, `ptx_dev`, `x86`, `arm`, `aarch64`, `hvx_128`, etc.

**Sources:** [src/LLVM_Runtime_Linker.cpp:13-700]()

### Platform-Specific Runtime Modules

Some runtime modules are conditionally compiled based on target architecture:

| Architecture | Modules | Purpose |
|--------------|---------|---------|
| **x86/x64** | `x86`, `x86_sse41`, `x86_avx`, `x86_avx2`, `x86_avx512`, `x86_amx` | Vector intrinsics |
| **ARM** | `arm`, `arm_no_neon`, `arm_cpu_features` | ARM-specific code |
| **AArch64** | `aarch64`, `aarch64_cpu_features` | 64-bit ARM |
| **Hexagon** | `hvx_128`, `hexagon_host`, `hexagon_dma`, `qurt_*` | DSP support |
| **PowerPC** | `powerpc`, `powerpc_cpu_features` | PowerPC support |
| **RISC-V** | `riscv_cpu_features` | RISC-V detection |
| **WebAssembly** | `wasm_math`, `wasm_cpu_features` | WebAssembly runtime |

**Sources:** [src/LLVM_Runtime_Linker.cpp:217-273](), [src/runtime/CMakeLists.txt:8-127]()

---

## Build Configuration Options

CMake provides numerous options to customize the Halide build. These are categorized into feature flags, backend selection, and tooling options.

### Core Build Options

```mermaid
graph TD
    BUILD["Build Configuration"]
    
    SHARED["BUILD_SHARED_LIBS<br/>Default: ON"]
    BUNDLE["Halide_BUNDLE_STATIC<br/>Bundle static deps"]
    
    RTTI["Halide_ENABLE_RTTI<br/>Default: ON"]
    EXCEPT["Halide_ENABLE_EXCEPTIONS<br/>Default: ON"]
    
    AUTOSCHED["WITH_AUTOSCHEDULERS<br/>Build schedulers"]
    TESTS["WITH_TESTS<br/>Build test suite"]
    TUTORIALS["WITH_TUTORIALS<br/>Build tutorials"]
    PYTHON["WITH_PYTHON_BINDINGS<br/>Python module"]
    SERIAL["WITH_SERIALIZATION<br/>Serialization support"]
    
    BUILD --> SHARED
    BUILD --> BUNDLE
    BUILD --> RTTI
    BUILD --> EXCEPT
    BUILD --> AUTOSCHED
    BUILD --> TESTS
    BUILD --> TUTORIALS
    BUILD --> PYTHON
    BUILD --> SERIAL
```

**Key Options:**
- `BUILD_SHARED_LIBS`: Build Halide as shared library (default: `ON`)
- `Halide_ENABLE_RTTI`: Enable C++ RTTI (required for Python bindings)
- `Halide_ENABLE_EXCEPTIONS`: Enable C++ exceptions
- `Halide_BUNDLE_STATIC`: Bundle LLVM and other static dependencies into `libHalide.a`
- `WITH_SERIALIZATION`: Include experimental serialization code (requires flatbuffers)

**Sources:** [CMakeLists.txt:56-253](), [src/CMakeLists.txt:12-695]()

### LLVM Backend Selection

Halide automatically detects which LLVM backends are available and enables corresponding target support:

```mermaid
graph LR
    FINDLLVM["find_package(Halide_LLVM)"]
    COMPONENTS["LLVM_COMPONENTS"]
    
    X86["X86"]
    ARM["ARM"]
    AARCH64["AArch64"]
    HEXAGON["Hexagon"]
    NVPTX["NVPTX"]
    WASM["WebAssembly"]
    RISCV["RISCV"]
    POWERPC["PowerPC"]
    
    DEFINES["Compile Definitions"]
    
    FINDLLVM --> COMPONENTS
    COMPONENTS --> X86
    COMPONENTS --> ARM
    COMPONENTS --> AARCH64
    COMPONENTS --> HEXAGON
    COMPONENTS --> NVPTX
    COMPONENTS --> WASM
    COMPONENTS --> RISCV
    COMPONENTS --> POWERPC
    
    X86 --> |"WITH_X86"| DEFINES
    ARM --> |"WITH_ARM"| DEFINES
    AARCH64 --> |"WITH_AARCH64"| DEFINES
    HEXAGON --> |"WITH_HEXAGON"| DEFINES
    NVPTX --> |"WITH_NVPTX"| DEFINES
    WASM --> |"WITH_WEBASSEMBLY"| DEFINES
```

The Makefile equivalents:
```makefile
WITH_X86 ?= $(findstring x86, $(LLVM_COMPONENTS))
WITH_ARM ?= $(findstring arm, $(LLVM_COMPONENTS))
WITH_HEXAGON ?= $(findstring hexagon, $(LLVM_COMPONENTS))
```

**Sources:** [CMakeLists.txt:207-209](), [Makefile:122-138](), [src/CMakeLists.txt:498-507]()

### GPU Backend Configuration

GPU backends (OpenCL, Metal, Vulkan, etc.) are always available in Halide, but require runtime libraries:

```mermaid
graph TD
    GPU["GPU Backend Configuration"]
    
    OPENCL["WITH_OPENCL<br/>OpenCL support"]
    METAL["WITH_METAL<br/>Metal support"]
    VULKAN["WITH_VULKAN<br/>Vulkan/SPIRV support"]
    D3D12["WITH_D3D12<br/>D3D12 Compute"]
    WEBGPU["WITH_WEBGPU<br/>WebGPU support"]
    SPIRV["WITH_SPIRV<br/>SPIRV codegen"]
    
    SPIRVHDR["SPIRV-Headers<br/>dependency"]
    VULKANHDR["VulkanHeaders<br/>dependency"]
    
    GPU --> OPENCL
    GPU --> METAL
    GPU --> VULKAN
    GPU --> D3D12
    GPU --> WEBGPU
    GPU --> SPIRV
    
    SPIRV --> SPIRVHDR
    VULKAN --> VULKANHDR
```

Unlike CPU backends, GPU support is not conditional on LLVM components. Instead:
- Compile-time definitions are always set (`WITH_OPENCL`, `WITH_METAL`, etc.)
- Runtime libraries are loaded dynamically or linked by user code
- Header-only dependencies (SPIRV-Headers, VulkanHeaders) are fetched if needed

**Sources:** [src/CMakeLists.txt:509-524](), [Makefile:130-184]()

### WebAssembly Executor Backend

For testing WebAssembly output, Halide can use either WABT or V8:

```mermaid
graph LR
    WASM["Halide_WASM_BACKEND"]
    
    WABT["wabt<br/>WebAssembly Binary Toolkit"]
    V8["V8<br/>JavaScript Engine"]
    OFF["OFF<br/>No Wasm testing"]
    
    WASM --> WABT
    WASM --> V8
    WASM --> OFF
    
    WABT --> WABTLIB["wabt::wabt library"]
    V8 --> V8LIB["V8::V8 library"]
```

Configuration: `set(Halide_WASM_BACKEND "wabt" CACHE STRING "...")`

**Sources:** [src/CMakeLists.txt:591-627](), [src/WasmExecutor.cpp:1-1800]()

---

## Build Process Flow Diagrams

### Library Build Process

```mermaid
graph TD
    SOURCES["Halide C++ Sources<br/>src/*.cpp"]
    HEADERS["Halide Headers<br/>src/*.h"]
    TEMPLATES["C/HTML Templates"]
    RUNTIME["Runtime Modules"]
    
    COMPILE["Compile Object Files<br/>$(BUILD_DIR)/*.o"]
    BINARY2CPP["binary2cpp<br/>Template Embedding"]
    INITMOD_GEN["Generate initmod files"]
    
    BUILD_HALIDE_H["build_halide_h<br/>Merge Headers"]
    HALIDE_H["include/Halide.h"]
    
    OBJECTS["Object Files"]
    INITMOD_OBJ["initmod Objects"]
    TEMPLATE_OBJ["Template Objects"]
    
    ARCHIVE["Archive or Link"]
    
    STATIC["libHalide.a"]
    SHARED["libHalide.so/dylib/dll"]
    
    SOURCES --> COMPILE
    COMPILE --> OBJECTS
    
    TEMPLATES --> BINARY2CPP
    BINARY2CPP --> TEMPLATE_OBJ
    
    RUNTIME --> INITMOD_GEN
    INITMOD_GEN --> INITMOD_OBJ
    
    HEADERS --> BUILD_HALIDE_H
    BUILD_HALIDE_H --> HALIDE_H
    
    OBJECTS --> ARCHIVE
    INITMOD_OBJ --> ARCHIVE
    TEMPLATE_OBJ --> ARCHIVE
    
    ARCHIVE --> STATIC
    ARCHIVE --> SHARED
```

**Sources:** [Makefile:816-1038](), [src/CMakeLists.txt:5-492]()

### Generator Workflow

The generator workflow allows ahead-of-time (AOT) compilation of Halide pipelines:

```mermaid
graph TD
    GENSRC["Generator Source<br/>my_generator.cpp"]
    
    ADDGEN["add_halide_generator()"]
    GENEXE["Generator Executable<br/>my_generator"]
    
    ADDLIB["add_halide_library()"]
    GENTARGET["Run Generator<br/>my_generator -g ... -o ..."]
    
    GENFILES["Generated Files<br/>*.h, *.a/.o, *.stmt, *.schedule.h"]
    
    USERCODE["User Application<br/>main.cpp"]
    LINK["Link Generated Library"]
    APP["Application Executable"]
    
    GENSRC --> ADDGEN
    ADDGEN --> GENEXE
    GENEXE --> ADDLIB
    ADDLIB --> GENTARGET
    GENTARGET --> GENFILES
    
    GENFILES --> LINK
    USERCODE --> LINK
    LINK --> APP
```

**CMake Functions:**
- `add_halide_generator(target ...)`: Creates generator executable
- `add_halide_library(output FROM generator ...)`: Runs generator, produces library

**Sources:** [cmake/HalideGeneratorHelpers.cmake:33-500]()

### Cross-Compilation Flow

```mermaid
graph LR
    HOST["Host Platform"]
    TARGET["Target Platform"]
    
    HOSTGEN["Build Generator<br/>for Host"]
    GENEXE["my_generator<br/>(host executable)"]
    
    RUNGEN["Run Generator<br/>with target=arm-64-linux"]
    
    TARGETLIB["Generated Library<br/>(ARM code)"]
    RUNTIME["Halide Runtime<br/>(ARM)"]
    
    TARGETAPP["Target Application<br/>(ARM)"]
    
    HOST --> HOSTGEN
    HOSTGEN --> GENEXE
    GENEXE --> RUNGEN
    RUNGEN --> |"cross-compile"| TARGET
    TARGET --> TARGETLIB
    TARGET --> RUNTIME
    TARGETLIB --> TARGETAPP
    RUNTIME --> TARGETAPP
```

**Key Insight:** Generators are always built for the host platform, then executed to produce code for any target platform. This is managed through CMake's crosscompiling support and separate build directories.

**Sources:** [cmake/HalideGeneratorHelpers.cmake:33-92](), [apps/hannk/cmake/superbuild/CMakeLists.txt:1-100]()

---

## Packaging and Installation

The packaging system allows Halide to be installed system-wide or included in projects via `find_package()`.

### Install Targets

```mermaid
graph TD
    INSTALL["CMake Install"]
    
    RUNTIME["Halide_Runtime<br/>Runtime libraries"]
    DEV["Halide_Development<br/>Headers, static libs"]
    DOC["Halide_Documentation<br/>Docs, tutorials"]
    
    LIBDIR["lib/<br/>Libraries"]
    INCDIR["include/<br/>Headers"]
    BINDIR["bin/<br/>Executables"]
    CMAKEDIR["lib/cmake/Halide/<br/>CMake configs"]
    TOOLSDIR["share/tools/<br/>Build tools"]
    DOCDIR["share/doc/<br/>Documentation"]
    
    INSTALL --> RUNTIME
    INSTALL --> DEV
    INSTALL --> DOC
    
    RUNTIME --> LIBDIR
    DEV --> LIBDIR
    DEV --> INCDIR
    DEV --> BINDIR
    DEV --> CMAKEDIR
    DEV --> TOOLSDIR
    DOC --> DOCDIR
```

**Install Components:**
- **Halide_Runtime**: Shared libraries needed at runtime
- **Halide_Development**: Headers, static libraries, CMake configs for development
- **Halide_Documentation**: README, LICENSE, tutorials

**Sources:** [packaging/CMakeLists.txt:1-284]()

### Package Configuration Files

Installed CMake configuration enables `find_package(Halide)`:

| File | Purpose |
|------|---------|
| `HalideConfig.cmake` | Main config, defines `Halide::Halide` target |
| `HalideConfigVersion.cmake` | Version compatibility checking |
| `HalideHelpersConfig.cmake` | Generator helper functions |
| `Halide-Interfaces.cmake` | Interface targets (Runtime, Tools, etc.) |
| `Halide-{static,shared}-targets.cmake` | Actual library targets |

**Sources:** [packaging/CMakeLists.txt:169-213]()

---

## Key Build Artifacts

### Directory Structure (Build Output)

```
build/
├── bin/
│   ├── libHalide.so           # Shared library (Linux)
│   ├── Halide_GenRT           # Runtime generator utility
│   └── build/                 # Intermediate files
│       ├── *.o                # Object files
│       └── initmod.*.cpp      # Generated runtime modules
├── lib/
│   ├── libHalide.a            # Static library
│   ├── libHalide_Adams2019.so # Autoscheduler plugins
│   └── cmake/
│       └── Halide/            # CMake package configs
└── include/
    ├── Halide.h               # Merged header
    └── HalideRuntime*.h       # Runtime headers
```

**Sources:** [Makefile:424-434](), [CMakeLists.txt:67-75]()

### Generated Files During Build

1. **Runtime Modules:** `initmod_*.cpp` - Embedded bitcode arrays
2. **Template Files:** `c_template_*.cpp`, `html_template_*.cpp` - Embedded resources
3. **Merged Header:** `Halide.h` - All public headers combined
4. **CMake Configs:** Package configuration for installation

**Sources:** [src/CMakeLists.txt:440-480]()

---

## Build System Dependencies

### Required Dependencies

```mermaid
graph TD
    HALIDE["Halide Build"]
    
    CXX["C++17 Compiler<br/>GCC 9+, Clang 9+, MSVC 2022"]
    CMAKE["CMake 3.28+"]
    LLVM["LLVM 20-22<br/>with backends"]
    CLANG["Clang<br/>(for runtime)"]
    
    HALIDE --> CXX
    HALIDE --> CMAKE
    HALIDE --> LLVM
    HALIDE --> CLANG
```

### Optional Dependencies

```mermaid
graph TD
    OPT["Optional Features"]
    
    FLATBUF["flatbuffers<br/>Serialization"]
    WABT["wabt<br/>Wasm testing"]
    V8["V8<br/>Wasm testing"]
    SPIRV["SPIRV-Headers<br/>Vulkan codegen"]
    VULKAN["VulkanHeaders<br/>Vulkan runtime"]
    PNG["libpng<br/>Image I/O"]
    JPEG["libjpeg<br/>Image I/O"]
    PYTHON["Python 3.8+<br/>Python bindings"]
    
    OPT --> FLATBUF
    OPT --> WABT
    OPT --> V8
    OPT --> SPIRV
    OPT --> VULKAN
    OPT --> PNG
    OPT --> JPEG
    OPT --> PYTHON
```

**Sources:** [CMakeLists.txt:200-253](), [README.md:150-190]()

---

## Configuration Examples

### Basic CMake Configuration

```cmake
# Minimum configuration
find_package(Halide REQUIRED)

add_executable(my_app main.cpp)
target_link_libraries(my_app PRIVATE Halide::Halide)
```

### Using Generators

```cmake
# Define generator
add_halide_generator(my_gen SOURCES my_gen.cpp)

# Generate library for specific target
add_halide_library(my_func FROM my_gen
                   TARGETS x86-64-linux-avx2)

# Use generated library
add_executable(my_app main.cpp)
target_link_libraries(my_app PRIVATE my_func)
```

**Sources:** [cmake/HalideGeneratorHelpers.cmake:33-600]()

### Custom Build Configuration

```bash
# Configure with specific options
cmake -G Ninja -S . -B build \
      -DCMAKE_BUILD_TYPE=Release \
      -DBUILD_SHARED_LIBS=ON \
      -DWITH_SERIALIZATION=ON \
      -DWITH_AUTOSCHEDULERS=ON \
      -DWITH_PYTHON_BINDINGS=ON \
      -DHalide_WASM_BACKEND=wabt

# Build
cmake --build build

# Install
cmake --install build --prefix /usr/local
```

**Sources:** [README.md:177-192](), [CMakeLists.txt:230-253]()

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [apps/CMakeLists.txt](apps/CMakeLists.txt)
- [apps/cuda_mat_mul/CMakeLists.txt](apps/cuda_mat_mul/CMakeLists.txt)
- [apps/hannk/cmake/superbuild/CMakeLists.txt](apps/hannk/cmake/superbuild/CMakeLists.txt)
- [cmake/BundleStatic.cmake](cmake/BundleStatic.cmake)
- [cmake/FindNodeJS.cmake](cmake/FindNodeJS.cmake)
- [cmake/FindV8.cmake](cmake/FindV8.cmake)
- [cmake/HalideGeneratorHelpers.cmake](cmake/HalideGeneratorHelpers.cmake)
- [cmake/HalideTargetHelpers.cmake](cmake/HalideTargetHelpers.cmake)
- [packaging/CMakeLists.txt](packaging/CMakeLists.txt)
- [src/CodeGen_WebAssembly.cpp](src/CodeGen_WebAssembly.cpp)
- [src/WasmExecutor.cpp](src/WasmExecutor.cpp)
- [src/autoschedulers/CMakeLists.txt](src/autoschedulers/CMakeLists.txt)
- [src/runtime/CMakeLists.txt](src/runtime/CMakeLists.txt)
- [src/runtime/wasm_math.ll](src/runtime/wasm_math.ll)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/generator/CMakeLists.txt](test/generator/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tutorial/CMakeLists.txt](tutorial/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes Halide's CMake build infrastructure, covering project configuration, target management, and the core CMake functions that enable AOT compilation workflows. It details how `add_halide_generator()` and `add_halide_library()` simplify building Halide pipelines, how runtime modules are compiled, and how the build system handles cross-compilation through the target triple system.

For information about using the installed CMake package in external projects, see the separate HalideCMakePackage.md documentation. For details on the target architecture system itself, see [Target Architecture System](#2.2). For runtime module linking mechanics, see [Runtime Module Compilation and Linking](#2.3).

---

## Project Structure and Configuration

The Halide CMake build system is organized with a top-level `CMakeLists.txt` that configures the project and delegates to subdirectories. The minimum required CMake version is 3.28.

**Main Project Configuration**

The root [CMakeLists.txt:22-28]() defines the project and enables testing:

```cmake
project(Halide
        VERSION 22.0.0
        DESCRIPTION "Halide compiler and libraries"
        HOMEPAGE_URL "https://halide-lang.org")

enable_testing()
```

**Module Path and Custom Helpers**

Custom CMake modules are loaded from the `cmake/` directory [CMakeLists.txt:48-52]():

- `BundleStatic.cmake` - Merges static library dependencies
- `HalideFeatures.cmake` - Feature flag management
- `HalideGeneratorHelpers.cmake` - Core generator and library functions
- `HalidePackageConfigHelpers.cmake` - Package configuration utilities

**Build Type Requirements**

The build system requires an explicit build type on single-config generators [CMakeLists.txt:58-65]() and enforces C++17 minimum [CMakeLists.txt:81-87]().

### Project Subdirectory Structure

```mermaid
graph TD
    Root["CMakeLists.txt<br/>(Root)"]
    Root --> Src["src/<br/>Halide Library"]
    Root --> Tools["tools/<br/>Build-time Tools"]
    Root --> Tests["test/<br/>Test Suites"]
    Root --> Tutorials["tutorial/<br/>Tutorial Code"]
    Root --> PythonBindings["python_bindings/<br/>Python Module"]
    Root --> Utils["util/<br/>Utility Programs"]
    Root --> Packaging["packaging/<br/>Install Rules"]
    
    Src --> Runtime["src/runtime/<br/>Runtime Modules"]
    Src --> Autoschedulers["src/autoschedulers/<br/>Scheduler Plugins"]
    
    Tests --> TestCorrectness["test/correctness/"]
    Tests --> TestGenerator["test/generator/"]
    Tests --> TestError["test/error/"]
    Tests --> TestWarning["test/warning/"]
    Tests --> TestPerformance["test/performance/"]
    Tests --> TestRuntime["test/runtime/"]
    Tests --> TestFuzz["test/fuzz/"]
    
    style Root fill:#e1f5ff
    style Src fill:#ffe1e1
    style Tests fill:#e1ffe1
```

Sources: [CMakeLists.txt:258-283](), [test/CMakeLists.txt:1-103]()

---

## Target Triple System

Halide uses target triples to specify compilation targets in the format `arch-bits-os-features`. The CMake build system defines three special meta-targets that are automatically computed.

### Meta-Target Computation

```mermaid
graph LR
    HostSystem["CMAKE_HOST_SYSTEM_PROCESSOR<br/>CMAKE_HOST_SYSTEM_NAME"]
    CMakeSystem["CMAKE_SYSTEM_PROCESSOR<br/>CMAKE_SYSTEM_NAME<br/>CMAKE_SIZEOF_VOID_P"]
    EnvVar["HL_TARGET<br/>environment variable"]
    
    HostSystem --> HostTarget["Halide_HOST_TARGET<br/>(e.g., x86-64-linux)"]
    CMakeSystem --> CMakeTarget["Halide_CMAKE_TARGET<br/>(e.g., arm-64-osx)"]
    
    HostTarget --> DefaultTarget{{"Halide_TARGET<br/>cache variable"}}
    CMakeTarget --> DefaultTarget
    EnvVar --> DefaultTarget
    
    DefaultTarget -->|"host == cmake"| UseHost["Use 'host'"]
    DefaultTarget -->|"host != cmake"| UseCmake["Use 'cmake'"]
    DefaultTarget -->|"HL_TARGET set"| UseEnv["Use HL_TARGET"]
    
    style HostTarget fill:#e1f5ff
    style CMakeTarget fill:#ffe1e1
    style DefaultTarget fill:#fff5e1
```

The `_Halide_host_target()` and `_Halide_cmake_target()` functions [cmake/HalideTargetHelpers.cmake:25-52]() normalize system information into Halide target strings. Architecture names are canonicalized (e.g., `amd64` → `x86`, `aarch64` → `arm`) and OS names are standardized (e.g., `Darwin` → `osx`, `Emscripten` → `wasmrt`).

### Target Variable Definitions

| Variable | Source | Purpose |
|----------|--------|---------|
| `Halide_HOST_TARGET` | Host system information | Matches the platform where `libHalide.so` runs |
| `Halide_CMAKE_TARGET` | CMake target system | Matches the platform being compiled for |
| `Halide_TARGET` | Cache variable or `HL_TARGET` env | Default target for `add_halide_library()` |

When cross-compiling, `Halide_HOST_TARGET` and `Halide_CMAKE_TARGET` differ. In this case, `add_halide_library()` must either specify an explicit `TARGETS` argument or use generators compiled for the host platform.

Sources: [cmake/HalideTargetHelpers.cmake:58-99](), [CMakeLists.txt:1-284]()

---

## Core CMake Functions

### add_halide_generator

Creates an executable target that implements one or more Halide generators. This function handles both C++ and Python generators and sets up proper export namespacing for cross-compilation scenarios.

**Function Signature:**

```cmake
add_halide_generator(target_name
    [SOURCES source1.cpp ...]
    [LINK_LIBRARIES lib1 lib2 ...]
    [PACKAGE_NAME name]
    [PACKAGE_NAMESPACE namespace]
    [EXPORT_FILE path]
    [PYSTUB generator_name])
```

**Key Arguments:**

- **SOURCES**: Generator implementation files (C++ or Python). Python generators must specify exactly one `.py` file.
- **LINK_LIBRARIES**: Additional libraries to link (C++ generators only).
- **PYSTUB**: For C++ generators, produces a Python stub module for the specified generator name.
- **PACKAGE_NAME**: Export package name (default: `${PROJECT_NAME}-halide_generators`).
- **PACKAGE_NAMESPACE**: Namespace for exported targets (default: `${PROJECT_NAME}::halide_generators::`).
- **EXPORT_FILE**: Path to export file (default: `${PROJECT_BINARY_DIR}/cmake/${PACKAGE_NAME}Config.cmake`).

**Python Generator Handling:**

When `SOURCES` matches `.py$` [cmake/HalideGeneratorHelpers.cmake:71-88](), the function creates a custom target (not an executable) and stores the Python source path in the `Halide_PYTHON_GENERATOR_SOURCE` property. This is later retrieved by `add_halide_library()`.

**C++ Generator Handling:**

For C++ sources [cmake/HalideGeneratorHelpers.cmake:90-118]():
- Creates an executable target
- Links against `Halide::Generator` interface
- Exports the target to the specified package
- Enables deprecation warnings unless `Halide_NO_DEFAULT_FLAGS` is set

**Cross-Compilation Support:**

The function calls `_Halide_try_load_generators()` [cmake/HalideGeneratorHelpers.cmake:145-166]() to locate pre-built generators when cross-compiling. This allows using host-compiled generators on a different target platform.

**Generator Workflow Diagram:**

```mermaid
graph TD
    AddGen["add_halide_generator(my_gen<br/>SOURCES gen.cpp)"]
    
    AddGen --> CheckPython{"SOURCES<br/>ends with .py?"}
    
    CheckPython -->|Yes| PythonGen["Create custom target<br/>Store source in<br/>Halide_PYTHON_GENERATOR_SOURCE"]
    CheckPython -->|No| CppGen["Create executable<br/>Link Halide::Generator"]
    
    CppGen --> SetProps["Set properties:<br/>NO_SYSTEM_FROM_IMPORTED<br/>Enable -Wdeprecated-declarations"]
    SetProps --> Export["Export to package:<br/>PROJECT_NAME::halide_generators::my_gen"]
    
    PythonGen --> PyProp["Store for later:<br/>Used by add_halide_library()"]
    
    Export --> UseCross["Cross-compile:<br/>find_package finds pre-built"]
    
    style AddGen fill:#e1f5ff
    style CppGen fill:#ffe1e1
    style PythonGen fill:#fff5e1
```

Sources: [cmake/HalideGeneratorHelpers.cmake:37-143]()

### add_halide_library

Invokes a Halide generator to produce compiled pipeline code and creates a CMake library target. This is the primary function for AOT compilation in the Halide build system.

**Function Signature:**

```cmake
add_halide_library(target_name
    [FROM generator_target]
    [GENERATOR generator_name]
    [FUNCTION_NAME function_name]
    [NAMESPACE namespace]
    [USE_RUNTIME runtime_target]
    [AUTOSCHEDULER scheduler_target]
    [C_BACKEND]
    [GRADIENT_DESCENT]
    [TARGETS target1 target2 ...]
    [FEATURES feat1 feat2 ...]
    [PARAMS param1=val1 param2=val2 ...]
    [PLUGINS plugin1 plugin2 ...]
    [ASSEMBLY out_var]
    [BITCODE out_var]
    [C_SOURCE out_var]
    [... other extra outputs ...])
```

**Core Arguments:**

- **FROM**: Generator target created by `add_halide_generator()`. If omitted, creates a generator named `${target_name}.generator` from `${target_name}_generator.cpp`.
- **GENERATOR**: Generator name within the generator target (default: target name).
- **FUNCTION_NAME**: Name of generated function (default: target name). Can include namespace using `::`.
- **TARGETS**: List of target triples or meta-targets (`host`, `cmake`). If omitted, uses `${Halide_TARGET}`.
- **USE_RUNTIME**: Pre-existing runtime library target. If omitted, creates `${target_name}.runtime`.

**Compilation Path Selection:**

```mermaid
graph TD
    CheckBackend{"C_BACKEND<br/>flag set?"}
    CheckBackend -->|Yes| CSource["library_type = c_source<br/>Compile with CMake toolchain"]
    CheckBackend -->|No| CheckCross{"is_crosscompiling?"}
    
    CheckCross -->|Yes| StaticLib["library_type = static_library<br/>Pre-compiled .a/.lib"]
    CheckCross -->|No| ObjectLib["library_type = object<br/>CMake OBJECT library"]
    
    CSource --> UseHalideRuntime["USE_RUNTIME = Halide::Runtime<br/>(header-only)"]
    StaticLib --> CreateRuntime["Create/reuse runtime target"]
    ObjectLib --> CreateRuntime
    
    style CheckBackend fill:#e1f5ff
    style StaticLib fill:#ffe1e1
    style ObjectLib fill:#fff5e1
```

The function determines compilation strategy [cmake/HalideGeneratorHelpers.cmake:586-592]():
- **C_BACKEND**: Generates C++ source compiled by the CMake toolchain
- **Cross-compiling**: Produces static library (`.a` or `.lib`) 
- **Native compilation**: Creates CMake `OBJECT` library for direct linking

**Runtime Management:**

If `USE_RUNTIME` is not specified, the function creates a runtime target `${target_name}.runtime` [cmake/HalideGeneratorHelpers.cmake:559-580]() by calling `add_halide_runtime()` with the same `TARGETS` argument. Multiple libraries can share a runtime by explicitly passing `USE_RUNTIME`.

**Extra Output Handling:**

Extra outputs are controlled by named arguments that specify output variables:

```cmake
add_halide_library(my_filter
    ASSEMBLY asm_out        # Sets ${asm_out} to path of .s file
    STMT stmt_out           # Sets ${stmt_out} to path of .stmt file
    SCHEDULE sched_out)     # Sets ${sched_out} to path of .schedule.h file
```

Valid extra output types [cmake/HalideGeneratorHelpers.cmake:454-472]() include:
- `ASSEMBLY`, `BITCODE`, `COMPILER_LOG`, `C_SOURCE`
- `CONCEPTUAL_STMT`, `CONCEPTUAL_STMT_HTML`
- `DEVICE_CODE`, `FEATURIZATION`, `FUNCTION_INFO_HEADER`
- `HLPIPE`, `LLVM_ASSEMBLY`
- `PYTHON_EXTENSION`, `PYTORCH_WRAPPER`, `REGISTRATION`
- `SCHEDULE`, `STMT`, `STMT_HTML`

**Multi-Target and Multi-Architecture:**

The function handles several multi-target scenarios:

1. **Multi-target with same architecture** [cmake/HalideGeneratorHelpers.cmake:240-248](): Generates multiple `.o` files plus a wrapper that dispatches at runtime.

2. **Multi-architecture (macOS Universal)** [cmake/HalideGeneratorHelpers.cmake:653-689](): Compiles separate libraries for each architecture (e.g., `x86-64-osx`, `arm-64-osx`) and uses `lipo` to merge them via `_Halide_lipo()`.

**Generator Invocation:**

The actual generator invocation is delegated to `_Halide_library_from_generator()` [cmake/HalideGeneratorHelpers.cmake:168-326]() which:
1. Validates plugins exist as targets
2. Appends `-no_runtime` to all targets
3. Constructs output file paths based on output types
4. Runs generator via `add_custom_command()`
5. Creates library target and links to runtime

Sources: [cmake/HalideGeneratorHelpers.cmake:444-828](), [test/generator/CMakeLists.txt:121-203]()

### add_halide_runtime

Creates a runtime library target for a given set of target triples. Runtime libraries contain the platform-specific support code needed to execute generated Halide pipelines.

**Function Signature:**

```cmake
add_halide_runtime(target_name
    [TARGETS target1 target2 ...]
    [NO_DEFAULT_TARGETS]
    [NO_THREADS value]
    [NO_DL_LIBS value])
```

**Implementation:**

The function is implemented in [src/CMakeLists.txt]() and creates an `INTERFACE` library that depends on pre-compiled runtime modules. The runtime is header-only from the CMake perspective but links to binary runtime modules that were compiled during the Halide build.

**Target Accumulation:**

Runtime targets track which target triples they support via the `Halide_RT_TARGETS` property. The `_Halide_add_targets_to_runtime()` function [cmake/HalideGeneratorHelpers.cmake:319-320]() appends new targets to this list when libraries are associated with the runtime.

**Runtime Module Compilation Flow:**

```mermaid
graph TD
    RuntimeCpp["Runtime C++ sources<br/>(e.g., cuda.cpp, opencl.cpp)"]
    RuntimeLL["Runtime LLVM sources<br/>(e.g., x86.ll, arm.ll)"]
    RuntimeBC["NVIDIA bitcode<br/>(libdevice.*.bc)"]
    
    RuntimeCpp --> Clang["Compile with clang<br/>-m32/-m64 -target ... -emit-llvm"]
    RuntimeLL --> LLVMAs["llvm-as"]
    RuntimeBC --> Binary2Cpp["binary2cpp"]
    
    Clang --> BC32["initmod.*_32.bc"]
    Clang --> BC64["initmod.*_64.bc"]
    LLVMAs --> BCLL["initmod.*.bc"]
    
    BC32 --> Binary2Cpp
    BC64 --> Binary2Cpp
    BCLL --> Binary2Cpp
    
    Binary2Cpp --> InitMod["_initmod_*.cpp<br/>embedded as C++ string literals"]
    
    InitMod --> HalideInitmod["Halide_initmod<br/>OBJECT library"]
    HalideInitmod --> LinkHalide["Linked into libHalide"]
    
    style Clang fill:#e1f5ff
    style Binary2Cpp fill:#ffe1e1
```

Runtime compilation happens in [src/runtime/CMakeLists.txt:1-365](). Each runtime module is compiled for both 32-bit and 64-bit variants with debug and non-debug versions.

Sources: [cmake/HalideGeneratorHelpers.cmake:551-580](), [src/runtime/CMakeLists.txt:1-365]()

---

## Runtime Module Compilation

Runtime modules provide the low-level implementations of Halide runtime functions. They are compiled at build time and embedded into `libHalide` as LLVM bitcode.

### Runtime Module Categories

**C++ Runtime Modules** [src/runtime/CMakeLists.txt:8-108]():

These are compiled from C++ source to LLVM bitcode for each platform variant (32/64-bit, debug/release, target-specific). Examples include:
- Platform-specific: `cuda.cpp`, `opencl.cpp`, `metal.cpp`, `vulkan.cpp`
- CPU features: `x86_cpu_features.cpp`, `arm_cpu_features.cpp`
- OS-specific: `posix_threads.cpp`, `windows_threads.cpp`, `qurt_threads.cpp`
- Memory management: `posix_allocator.cpp`, `qurt_allocator.cpp`

**LLVM Assembly Runtime Modules** [src/runtime/CMakeLists.txt:110-126]():

Hand-written LLVM IR for architecture-specific operations:
- `x86.ll`, `x86_avx.ll`, `x86_sse41.ll` - x86 intrinsics
- `arm.ll`, `arm_no_neon.ll` - ARM intrinsics
- `aarch64.ll` - ARM64 intrinsics
- `hvx_128.ll` - Hexagon HVX SIMD
- `ptx_dev.ll` - CUDA device code

**NVIDIA Device Code** [src/runtime/CMakeLists.txt:128-132]():

Pre-compiled LLVM bitcode from NVIDIA's libdevice:
- `libdevice.compute_20.10.bc`
- `libdevice.compute_30.10.bc`
- `libdevice.compute_35.10.bc`

### Compilation Process

**For C++ Modules:**

Each C++ runtime module is compiled multiple times [src/runtime/CMakeLists.txt:192-293]():

1. **Per-platform loop**: 32-bit and 64-bit targets
2. **Per-OS loop**: Windows, generic Unix, WebAssembly variants
3. **Debug variants**: Standard and `_debug` suffix

The compilation command uses Halide's bundled `clang`:

```cmake
add_custom_command(OUTPUT "${LL}"
    COMMAND clang ${RUNTIME_CXX_FLAGS} -m${j} -target ${TARGET} 
            -emit-llvm -S -MD -MF "${basename}.d"
            -o "${LL}" "${SOURCE}"
    DEPENDS clang "${SOURCE}"
    DEPFILE "${basename}.d")
```

Compiler flags [src/runtime/CMakeLists.txt:162-190]() include:
- `-ffreestanding` - No hosted environment
- `-fno-exceptions -fno-rtti` - Minimal C++ features
- `-fno-threadsafe-statics` - No TLS for static locals
- `-fno-vectorize` - Manual vectorization control

**For LLVM Assembly Modules:**

LLVM `.ll` files are assembled directly [src/runtime/CMakeLists.txt:297-317]():

```cmake
add_custom_command(OUTPUT "${BC}"
    COMMAND llvm-as "${LL_TRANSFORMED}" -o "${BC}"
    DEPENDS llvm-as "${LL_TRANSFORMED}")
```

**Embedding with binary2cpp:**

All bitcode is converted to C++ string literals [src/runtime/CMakeLists.txt:286-289](), [src/runtime/CMakeLists.txt:312-316]():

```cmake
add_custom_command(OUTPUT "${INITMOD}"
    COMMAND binary2cpp ${SYMBOL} < "${BC}" > "${INITMOD}"
    DEPENDS "${BC}" binary2cpp)
```

The generated `_initmod_*.cpp` files are collected into the `Halide_initmod` object library [src/runtime/CMakeLists.txt:154-158]() which is then linked into `libHalide`.

### Runtime Headers

Runtime headers [src/runtime/CMakeLists.txt:134-148]() are also embedded:

- `HalideRuntime.h` - Main runtime API
- `HalideBuffer.h` - Buffer management
- `HalideRuntimeCuda.h`, `HalideRuntimeOpenCL.h`, etc. - GPU-specific APIs
- `HalidePyTorchHelpers.h` - PyTorch integration

These headers are embedded using the same `binary2cpp` mechanism [src/runtime/CMakeLists.txt:336-343]().

Sources: [src/runtime/CMakeLists.txt:1-365](), [tools/CMakeLists.txt:8-12]()

---

## Build Options and Features

Halide defines numerous build options through the `Halide_feature()` function, which manages cache variables with dependency checking.

### Major Build Features

**Core Options** [CMakeLists.txt:230-252]():

| Option | Default | Dependencies | Description |
|--------|---------|--------------|-------------|
| `BUILD_SHARED_LIBS` | `ON` | None | Build Halide as shared library |
| `Halide_BUNDLE_STATIC` | `OFF` | `NOT BUILD_SHARED_LIBS` | Bundle static dependencies into libHalide |
| `Halide_ENABLE_EXCEPTIONS` | `ON` | None | Enable C++ exceptions |
| `Halide_ENABLE_RTTI` | `ON` | `LLVM_ENABLE_RTTI` | Enable RTTI (required for Python) |

**Optional Components** [CMakeLists.txt:239-252]():

| Option | Default | Dependencies | Description |
|--------|---------|--------------|-------------|
| `WITH_AUTOSCHEDULERS` | `ON` | `BUILD_SHARED_LIBS` | Build autoscheduler plugins |
| `WITH_PYTHON_BINDINGS` | `ON` | Exceptions, RTTI | Build Python module |
| `WITH_SERIALIZATION` | `ON` | None | Include serialization code |
| `WITH_TESTS` | `TOP_LEVEL` | None | Build test suite |
| `WITH_TUTORIALS` | `TOP_LEVEL` | None | Build tutorials |
| `WITH_UTILS` | `TOP_LEVEL` | None | Build utility programs |
| `WITH_PACKAGING` | `TOP_LEVEL` | None | Install CMake package rules |
| `WITH_DOCS` | `OFF` | None | Generate Doxygen docs |

**Test Categories** [test/CMakeLists.txt:26-49]():

```mermaid
graph LR
    AllTests["WITH_TESTS"]
    
    AllTests --> Correctness["WITH_TEST_CORRECTNESS"]
    AllTests --> Error["WITH_TEST_ERROR"]
    AllTests --> Warning["WITH_TEST_WARNING"]
    AllTests --> Performance["WITH_TEST_PERFORMANCE"]
    AllTests --> Generator["WITH_TEST_GENERATOR"]
    AllTests --> Runtime["WITH_TEST_RUNTIME<br/>(requires non-MSVC)"]
    AllTests --> Fuzz["WITH_TEST_FUZZ<br/>(requires HAS_FUZZ_FLAGS)"]
    AllTests --> AutoSchedule["WITH_TEST_AUTO_SCHEDULE<br/>(requires WITH_AUTOSCHEDULERS)"]
    
    style AllTests fill:#e1f5ff
```

### Compiler Warnings

The `set_halide_compiler_warnings()` function [CMakeLists.txt:126-195]() configures a comprehensive set of warnings for Halide targets. It enables:

- `-Wall` for GCC/Clang
- `-Wcast-qual`, `-Wignored-qualifiers` for all compilers
- `-Woverloaded-virtual`, `-Wsuggest-override` for C++ code
- `/W3` for MSVC with specific warnings disabled

### CCache Support

When `Halide_CCACHE_BUILD` is enabled [CMakeLists.txt:89-112]():

```cmake
find_program(CCACHE_PROGRAM ccache REQUIRED)
set(CMAKE_C_COMPILER_LAUNCHER ${CMAKE_COMMAND} -E env 
    ${Halide_CCACHE_PARAMS} ${CCACHE_PROGRAM})
```

PCH timestamps are disabled for Clang when using CCache to avoid cache misses.

Sources: [CMakeLists.txt:89-252](), [test/CMakeLists.txt:20-103]()

---

## Packaging and Installation

### Installation Paths

Custom installation paths [packaging/CMakeLists.txt:8-18]():

| Variable | Default | Contents |
|----------|---------|----------|
| `Halide_INSTALL_CMAKEDIR` | `lib/cmake/Halide` | Main CMake package files |
| `Halide_INSTALL_HELPERSDIR` | `lib/cmake/HalideHelpers` | Platform-independent helpers |
| `Halide_INSTALL_PLUGINDIR` | `lib` | Autoscheduler plugins |
| `Halide_INSTALL_TOOLSDIR` | `share/tools` | Build-time tools and sources |

### Installed Targets

**Main Exports** [packaging/CMakeLists.txt:43-66]():

```cmake
install(TARGETS Halide Halide_Generator Halide_GenGen
        EXPORT Halide_Targets
        ...)

install(EXPORT Halide_Targets
        DESTINATION ${Halide_INSTALL_CMAKEDIR}
        NAMESPACE Halide::
        FILE Halide-${type}-targets.cmake)
```

Creates separate export files for static and shared builds:
- `Halide-static-targets.cmake`
- `Halide-shared-targets.cmake`

**Interface Targets** [packaging/CMakeLists.txt:72-88]():

```cmake
install(TARGETS Halide_Runtime Halide_Tools Halide_ImageIO 
        Halide_RunGenMain Halide_ThreadPool
        EXPORT Halide_Interfaces
        ...)
```

These targets provide headers and link dependencies without compiled code.

### Package Configuration Files

```mermaid
graph TD
    HalideConfig["HalideConfig.cmake"]
    HalideHelpers["HalideHelpersConfig.cmake"]
    
    HalideConfig --> LoadHelpers["find_package(HalideHelpers)"]
    HalideConfig --> LoadTargets["include(Halide-static/shared-targets.cmake)"]
    HalideConfig --> LoadDeps["include(Halide-static/shared-deps.cmake)"]
    
    LoadHelpers --> HelperFuncs["add_halide_library()<br/>add_halide_generator()<br/>add_halide_runtime()"]
    
    LoadTargets --> Targets["Halide::Halide<br/>Halide::Generator<br/>Halide::Runtime"]
    
    LoadDeps --> FindDeps["find_dependency(Halide_LLVM)<br/>find_dependency(Threads)"]
    
    HelperFuncs --> CMakeHelpers["HalideGeneratorHelpers.cmake<br/>HalideTargetHelpers.cmake<br/>TargetExportScript.cmake"]
    
    style HalideConfig fill:#e1f5ff
    style HalideHelpers fill:#ffe1e1
```

The configuration files [packaging/CMakeLists.txt:200-212]() are generated by `configure_package_config_file()`:

- `HalideConfig.cmake` - Main package file, loads targets and dependencies
- `HalideHelpersConfig.cmake` - Generator/library helper functions
- `HalideConfigVersion.cmake` - Version compatibility checking (SameMajorVersion)

**Dependency Management:**

The `_Halide_install_pkgdeps()` function [packaging/CMakeLists.txt:235-240]() generates `Halide-{static,shared}-deps.cmake` which contains `find_dependency()` calls for LLVM, threading, and other requirements.

### Documentation and Tools

**Documentation Installation** [packaging/CMakeLists.txt:121-157]():

```cmake
install(FILES README.md LICENSE.txt
        TYPE DOC)

install(DIRECTORY doc tutorial
        TYPE DOC
        FILES_MATCHING PATTERN "*.md" ...)
```

**Build Tools** [packaging/CMakeLists.txt:80-88]():

```cmake
install(FILES tools/RunGenMain.cpp
        DESTINATION ${Halide_INSTALL_TOOLSDIR})

install(TARGETS Halide_GenRT
        COMPONENT Halide_Development)
```

The `Halide_GenRT` executable (gengen) is installed for building custom runtimes. `RunGenMain.cpp` is installed as source for users to link against when using the RunGen interface.

### CPack Configuration

CPack variables [packaging/CMakeLists.txt:264-288]() define package metadata and automatic filename generation based on target architecture. For multi-architecture macOS builds, the architecture tag is simplified to `universal2`.

Sources: [packaging/CMakeLists.txt:1-311]()

---

## Integration Patterns

### Using Halide in External Projects

After `find_package(Halide)`, external projects can use the helper functions:

```cmake
find_package(Halide REQUIRED)

# Create generator executable
add_halide_generator(my_gen.generator SOURCES my_gen.cpp)

# Generate and compile pipeline
add_halide_library(my_filter FROM my_gen.generator)

# Link against filter
add_executable(my_app main.cpp)
target_link_libraries(my_app PRIVATE my_filter)
```

### Cross-Compilation Workflow

```mermaid
graph TD
    HostBuild["Host Build<br/>Build generators for host platform"]
    CrossBuild["Cross Build<br/>Build pipelines for target platform"]
    
    HostBuild --> ExportGen["Export generators to<br/>PROJECT-halide_generators"]
    
    CrossBuild --> FindGen["find_package(PROJECT-halide_generators<br/>CMAKE_FIND_ROOT_PATH_BOTH)"]
    FindGen --> LoadGen["Load pre-built generator executables"]
    LoadGen --> GenLibs["add_halide_library<br/>runs host generator<br/>produces target code"]
    
    ExportGen -.provides.-> FindGen
    
    style HostBuild fill:#e1f5ff
    style CrossBuild fill:#ffe1e1
```

The pattern [cmake/HalideGeneratorHelpers.cmake:145-166]():

1. Build generators with host toolchain
2. Export to `${PROJECT_NAME}-halide_generators` package
3. Set `${PROJECT_NAME}-halide_generators_ROOT` in cross build
4. Cross build finds and runs host generators

### WebAssembly Special Case

For Emscripten/WASM targets [test/generator/CMakeLists.txt:15-93]():

```cmake
function(add_wasm_executable TARGET)
    find_program(EMCC emcc REQUIRED ...)
    
    add_custom_command(
        OUTPUT "${TARGET}.wasm" "${TARGET}.js"
        COMMAND ${EMCC} ${EMCC_FLAGS} ${INCLUDES} ${SRCS} ${DEPS}
                -o "${TARGET}.js"
        ...)
    
    add_custom_target("${TARGET}" ALL
                      DEPENDS "${TARGET}.wasm" "${TARGET}.js")
endfunction()

function(add_wasm_halide_test TARGET)
    find_package(NodeJS 16.13 REQUIRED)
    add_halide_test("${TARGET}"
        COMMAND "${NodeJS_EXECUTABLE}" 
                "${Halide_SOURCE_DIR}/tools/launch_wasm_test.js"
                "${CMAKE_CURRENT_BINARY_DIR}/${TARGET}.js"
                "${Halide_TARGET}")
endfunction()
```

WASM targets require special linking with Emscripten and execution through Node.js.

### Hexagon Cross-Compilation

Hexagon DSP support requires a two-stage build [apps/hannk/cmake/superbuild/CMakeLists.txt:1-100]():

```mermaid
graph LR
    SuperBuild["Superbuild<br/>CMakeLists.txt"]
    
    SuperBuild --> HostBuild["hannk_host<br/>ExternalProject"]
    SuperBuild --> CrossBuild["hannk<br/>ExternalProject"]
    
    HostBuild --> HostGenDir["Build directory<br/>with generators"]
    
    CrossBuild --> UseHost["hannk-halide_generators_ROOT<br/>points to host build"]
    
    HostGenDir -.provides generators.-> UseHost
    
    style SuperBuild fill:#e1f5ff
    style HostBuild fill:#ffe1e1
    style CrossBuild fill:#fff5e1
```

The superbuild pattern delegates to two `ExternalProject_Add()` invocations: one for host generators and one for the cross-compiled target.

Sources: [cmake/HalideGeneratorHelpers.cmake:145-166](), [apps/hannk/cmake/superbuild/CMakeLists.txt:1-100](), [test/generator/CMakeLists.txt:15-111]()

---

## Key File Summary

| File | Purpose |
|------|---------|
| `CMakeLists.txt` | Root project configuration, subdirectory inclusion, compiler settings |
| `cmake/HalideGeneratorHelpers.cmake` | `add_halide_generator()`, `add_halide_library()`, core AOT functions |
| `cmake/HalideTargetHelpers.cmake` | Target triple computation, `Halide_HOST_TARGET`, `Halide_CMAKE_TARGET` |
| `cmake/BundleStatic.cmake` | `bundle_static()` - merge static library dependencies |
| `src/runtime/CMakeLists.txt` | Compile runtime modules to bitcode, embed with `binary2cpp` |
| `packaging/CMakeLists.txt` | Install rules, package config files, export targets |
| `test/generator/CMakeLists.txt` | Generator test infrastructure, WASM support helpers |
| `tutorial/CMakeLists.txt` | Tutorial build rules using `add_halide_library()` |

Sources: [CMakeLists.txt:1-284](), [cmake/HalideGeneratorHelpers.cmake:1-1060](), [cmake/HalideTargetHelpers.cmake:1-100](), [src/runtime/CMakeLists.txt:1-365](), [packaging/CMakeLists.txt:1-311]()

---

# Page: Target Architecture System

# Target Architecture System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [python_bindings/src/halide/halide_/PyEnums.cpp](python_bindings/src/halide/halide_/PyEnums.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/LLVM_Runtime_Linker.cpp](src/LLVM_Runtime_Linker.cpp)
- [src/Lower.cpp](src/Lower.cpp)
- [src/Target.cpp](src/Target.cpp)
- [src/Target.h](src/Target.h)
- [src/runtime/HalideRuntime.h](src/runtime/HalideRuntime.h)

</details>



## Purpose and Scope

The Target Architecture System defines and manages the compilation target for Halide pipelines, specifying the operating system, processor architecture, bit width, processor tuning, and optional features. This system controls code generation, runtime module selection, instruction set usage, and device API availability. It is central to Halide's cross-compilation capabilities and performance optimization.

For information about code generation backends, see [CPU Architecture Backends](#6.2) and [GPU Device Code Generators](#6.3). For runtime module compilation based on target specifications, see [Runtime Module Compilation and Linking](#2.3).

---

## Target Structure Overview

The `Target` struct is the core data structure that encapsulates all target-related information. It consists of five primary components that together define the complete compilation environment.

```mermaid
graph TB
    Target["Target struct<br/>(src/Target.h)"]
    
    Target --> OS["OS enum<br/>Operating System"]
    Target --> Arch["Arch enum<br/>Architecture"]
    Target --> Bits["bits: int<br/>32 or 64"]
    Target --> Processor["processor_tune: Processor<br/>CPU-specific tuning"]
    Target --> Features["features: bitset&lt;FeatureEnd&gt;<br/>Optional capabilities"]
    Target --> VectorBits["vector_bits: int<br/>Fixed vector size hint"]
    
    OS --> OSValues["OSUnknown, Linux, Windows,<br/>OSX, Android, IOS, QuRT,<br/>NoOS, Fuchsia, WebAssemblyRuntime"]
    
    Arch --> ArchValues["ArchUnknown, X86, ARM,<br/>Hexagon, POWERPC,<br/>WebAssembly, RISCV"]
    
    Processor --> ProcValues["ProcessorGeneric, K8, AMDFam10,<br/>BdVer1-4, BtVer1-2,<br/>ZnVer1-5"]
    
    Features --> FeatureCategories["ISA Extensions<br/>Device APIs<br/>Debug/Profile<br/>Code Generation"]
    
    FeatureCategories --> ISA["SSE41, AVX, AVX2, AVX512,<br/>NEON, HVX, SVE, RVV"]
    FeatureCategories --> Device["CUDA, OpenCL, Metal,<br/>Vulkan, D3D12Compute, WebGPU"]
    FeatureCategories --> Debug["Debug, Profile, TSAN, ASAN,<br/>EnableBacktraces, NoAsserts"]
    FeatureCategories --> CodeGen["JIT, NoRuntime, LargeBuffers,<br/>StrictFloat, EmbedBitcode"]
```

**Sources:** [src/Target.h:18-383](), [src/Target.cpp:220-528]()

---

## Target String Format

Targets are commonly specified as strings with the format: `arch-bits-os-processor-feature1-feature2-...`. The system provides parsing and validation for these target strings.

### String Components and Parsing

| Component | Position | Example Values | Required |
|-----------|----------|----------------|----------|
| Architecture | 1st | `x86`, `arm`, `hexagon`, `wasm`, `riscv`, `powerpc` | Yes* |
| Bits | 2nd | `32`, `64` | Yes* |
| Operating System | 3rd | `linux`, `windows`, `osx`, `android`, `ios`, `qurt`, `noos` | Yes* |
| Processor Tune | 4th | `tune_znver4`, `tune_generic`, `tune_k8` | Optional |
| Features | 5th+ | `avx512`, `cuda`, `opencl`, `debug`, `no_runtime` | Optional |

\* If omitted, uses host detection values from `get_host_target()`

```mermaid
graph LR
    InputString["Target String<br/>'x86-64-linux-avx2-cuda'"]
    Parser["Target::Target(string)<br/>(Target.cpp:688-909)"]
    
    InputString --> Parser
    
    Parser --> ParseArch["lookup_arch()<br/>maps to Target::X86"]
    Parser --> ParseBits["parse bits<br/>64"]
    Parser --> ParseOS["lookup_os()<br/>maps to Target::Linux"]
    Parser --> ParseFeatures["feature_from_name()<br/>maps to AVX2, CUDA"]
    
    ParseArch --> TargetObj["Target object"]
    ParseBits --> TargetObj
    ParseOS --> TargetObj
    ParseFeatures --> TargetObj
    
    Validate["validate_features()<br/>checks compatibility"]
    TargetObj --> Validate
```

**String Parsing Functions:**
- Constructor: [src/Target.cpp:688-909]()
- Feature name mapping: `feature_name_map` [src/Target.cpp:656-773]()
- OS name mapping: `os_name_map` [src/Target.cpp:591-601]()
- Arch name mapping: `arch_name_map` [src/Target.cpp:613-621]()
- Processor name mapping: `processor_name_map` [src/Target.cpp:639-655]()

**Sources:** [src/Target.cpp:591-909]()

---

## Host Target Detection

The system automatically detects the host machine's capabilities to establish a baseline target. This detection occurs once per process and is cached for performance.

```mermaid
graph TB
    GetHost["get_host_target()<br/>(Target.cpp:521-528)"]
    CalcHost["calculate_host_target()<br/>(Target.cpp:220-488)"]
    
    GetHost --> Cache["static Target host_target<br/>(cached)"]
    Cache --> CalcHost
    
    CalcHost --> DetectOS["Detect OS<br/>__linux__, _WIN32, __APPLE__"]
    CalcHost --> DetectArch["Detect Architecture<br/>__x86_64__, __arm__, __powerpc__"]
    CalcHost --> DetectBits["Detect Bit Width<br/>sizeof(size_t)"]
    
    subgraph X86_Detection["X86-Specific Detection"]
        CPUID["cpuid() instruction<br/>(Target.cpp:70-84)"]
        VendorSig["get_vendor_signature()<br/>Intel or AMD?"]
        FamilyModel["detect_family_and_model()<br/>(Target.cpp:117-128)"]
        FeatureBits["Check CPUID feature bits<br/>SSE41, AVX, AVX2, AVX512"]
        AMDProc["get_amd_processor()<br/>ZnVer1-5, BdVer1-4"]
        
        CPUID --> VendorSig
        CPUID --> FeatureBits
        VendorSig --> FamilyModel
        FamilyModel --> AMDProc
    end
    
    subgraph ARM_Detection["ARM-Specific Detection"]
        ARMLinux["Linux: getauxval(AT_HWCAP)<br/>(Target.cpp:260-280)"]
        ARMApple["macOS: sysctl()<br/>(Target.cpp:245-257)"]
        ARMWindows["Windows: IsProcessorFeaturePresent()<br/>(Target.cpp:283-304)"]
        ARMFeats["Detect: DotProd, Fp16,<br/>SVE, SVE2"]
        
        ARMLinux --> ARMFeats
        ARMApple --> ARMFeats
        ARMWindows --> ARMFeats
    end
    
    DetectArch --> X86_Detection
    DetectArch --> ARM_Detection
    
    X86_Detection --> InitFeatures["initial_features vector"]
    ARM_Detection --> InitFeatures
    
    InitFeatures --> TargetResult["Target object with<br/>detected capabilities"]
```

**Platform-Specific Detection Methods:**

| Platform | Detection Method | Code Location |
|----------|------------------|---------------|
| X86/x64 | `cpuid` instruction, vendor signature | [src/Target.cpp:70-84](), [96-115]() |
| ARM Linux | `getauxval(AT_HWCAP)` for hardware caps | [src/Target.cpp:260-280]() |
| ARM macOS | `sysctlbyname()` for feature flags | [src/Target.cpp:209-257]() |
| ARM Windows | `IsProcessorFeaturePresent()` | [src/Target.cpp:283-304]() |
| PowerPC | `getauxval(AT_HWCAP)` / `elf_aux_info()` | [src/Target.cpp:314-333]() |
| RISC-V | Architecture compile-time macro | [src/Target.cpp:238-239]() |

**Sources:** [src/Target.cpp:220-528]()

---

## Feature Flag System

Features are optional capabilities stored as a bitset of 192+ flags. They control instruction set extensions, device APIs, debugging facilities, and code generation options.

### Feature Categories

```mermaid
graph TB
    Features["Target::Feature enum<br/>(Target.h:84-188)"]
    
    Features --> ISA["Instruction Set<br/>Architecture Extensions"]
    Features --> DeviceAPI["Device API<br/>Enablement"]
    Features --> DebugProf["Debug and<br/>Profiling"]
    Features --> CodeGenOpts["Code Generation<br/>Options"]
    Features --> MemoryOpts["Memory and<br/>Buffer Options"]
    
    ISA --> X86ISA["X86: SSE41, AVX, AVX2,<br/>FMA, F16C, AVX512*,<br/>AVXVNNI, AVX10_1, X86APX"]
    ISA --> ARMISA["ARM: NoNEON, ARMv7s,<br/>SVE, SVE2, ARMDotProd,<br/>ARMFp16, ARMv8a-ARMv89a"]
    ISA --> HexagonISA["Hexagon: HVX_128,<br/>HVX_v62, HVX_v65,<br/>HVX_v66, HVX_v68"]
    ISA --> OtherISA["PowerPC: VSX, POWER_ARCH_2_07<br/>RISC-V: RVV<br/>Wasm: WasmSimd128"]
    
    DeviceAPI --> GPU["CUDA (+ CUDACapability*),<br/>OpenCL (+ CLDoubles, CLHalf),<br/>Metal, Vulkan (+ VulkanV*),<br/>D3D12Compute, WebGPU"]
    DeviceAPI --> Special["HexagonDma, EGL, SPIRV"]
    
    DebugProf --> Debug["Debug, EnableBacktraces,<br/>NoAsserts, CheckUnsafePromises"]
    DebugProf --> Sanitizers["TSAN, ASAN, MSAN,<br/>SanitizerCoverage"]
    DebugProf --> Trace["TraceLoads, TraceStores,<br/>TraceRealizations, TracePipeline"]
    DebugProf --> Profile["Profile, ProfileByTimer"]
    
    CodeGenOpts --> Runtime["JIT, NoRuntime,<br/>UserContext, EmbedBitcode"]
    CodeGenOpts --> FloatMode["StrictFloat, SoftFloatABI,<br/>FuzzFloatStores"]
    CodeGenOpts --> Misc["CPlusPlusMangling,<br/>EnableLLVMLoopOpt,<br/>LLVMLargeCodeModel,<br/>NoBoundsQuery, Simulator"]
    
    MemoryOpts --> Buffers["LargeBuffers<br/>(enables 2^63-1 buffer sizes)"]
```

**Feature Operations:**
- Set feature: `Target::set_feature(Feature f, bool value)` [src/Target.h:225]()
- Check feature: `Target::has_feature(Feature f)` [src/Target.h:229]()
- Copy with feature: `Target::with_feature(Feature f)` [src/Target.h:243]()
- Validate compatibility: `Target::validate_features()` [src/Target.cpp:1047-1259]()

**Sources:** [src/Target.h:84-188](), [src/Target.cpp:656-773](), [src/Target.cpp:1047-1259]()

---

## LLVM Integration

The Target system translates Halide target specifications into LLVM's target triple and data layout formats, which drive LLVM's code generation.

```mermaid
graph TB
    HalideTarget["Halide Target Object"]
    
    HalideTarget --> GetTriple["get_triple_for_target()<br/>(LLVM_Runtime_Linker.cpp:446-672)"]
    HalideTarget --> GetDataLayout["get_data_layout_for_target()<br/>(LLVM_Runtime_Linker.cpp:340-415)"]
    
    GetTriple --> TripleArch["Set llvm::Triple::Arch<br/>x86, x86_64, arm, aarch64,<br/>powerpc, hexagon, wasm"]
    GetTriple --> TripleOS["Set llvm::Triple::OS<br/>Linux, Win32, MacOSX,<br/>IOS, Fuchsia"]
    GetTriple --> TripleEnv["Set llvm::Triple::Environment<br/>GNU, MSVC, EABI, Android"]
    GetTriple --> TripleVendor["Set llvm::Triple::Vendor<br/>Apple, PC, Unknown"]
    GetTriple --> OSVersion["get_os_version_constraint()<br/>(LLVM_Runtime_Linker.cpp:423-442)"]
    
    TripleArch --> LLVMTriple["llvm::Triple object"]
    TripleOS --> LLVMTriple
    TripleEnv --> LLVMTriple
    TripleVendor --> LLVMTriple
    OSVersion --> LLVMTriple
    
    GetDataLayout --> LayoutString["LLVM Data Layout String<br/>e-m:e-p:64:64-i64:64-..."]
    
    LLVMTriple --> LLVMCodeGen["LLVM Target Machine<br/>Code Generation"]
    LayoutString --> LLVMCodeGen
```

**Triple Construction Examples:**

| Halide Target | LLVM Triple | Data Layout Prefix |
|---------------|-------------|-------------------|
| `x86-64-linux` | `x86_64-unknown-linux-gnu` | `e-m:e-p270:32:32-...` |
| `x86-32-windows` | `i386-pc-win32-msvc` | `e-m:x-p:32:32-...` |
| `arm-64-osx` | `arm64-apple-macosx` | `e-m:o-p270:32:32-...` |
| `arm-32-android` | `arm-unknown-linux-android` | `e-m:e-p:32:32-...` |
| `hexagon-32` | `hexagon-unknown-elf` | `e-m:e-p:32:32:32-...` |
| `wasm-32` | `wasm32-unknown-unknown` | `e-m:e-p:32:32-...` |

**Sources:** [src/LLVM_Runtime_Linker.cpp:340-672]()

---

## Runtime Module Selection

The Target determines which runtime modules are linked based on OS, architecture, and enabled features. Each runtime component is compiled for specific target configurations.

```mermaid
graph TB
    Target["Target Specification"]
    
    Target --> OSCheck["Check Target.os"]
    Target --> ArchCheck["Check Target.arch"]
    Target --> FeatureCheck["Check Target features"]
    Target --> BitsCheck["Check Target.bits"]
    Target --> DebugCheck["Check debug mode"]
    
    subgraph Runtime_CPP["C++ Runtime Modules<br/>(32/64-bit, debug/release)"]
        Universal["Universal Modules<br/>halide_buffer_t, errors,<br/>device_interface, tracing"]
        
        OSModules["OS-Specific<br/>posix_*, windows_*, osx_*,<br/>android_*, linux_*, ios_*"]
        
        ArchModules["Arch-Specific<br/>x86_cpu_features,<br/>arm_cpu_features,<br/>aarch64_cpu_features,<br/>hexagon_cpu_features"]
        
        FeatureModules["Feature-Specific<br/>cuda, opencl, metal,<br/>vulkan, hexagon_host"]
    end
    
    subgraph Runtime_LL["LLVM Bitcode Modules<br/>(arch-specific)"]
        MathLL["Math: posix_math,<br/>win32_math, wasm_math"]
        
        ISALL["ISA: x86, x86_sse41,<br/>x86_avx, x86_avx2, x86_avx512,<br/>x86_amx, arm, arm_no_neon,<br/>aarch64, hvx_128, powerpc"]
        
        DeviceLL["Device: ptx_dev,<br/>ptx_compute_20/30/35"]
    end
    
    OSCheck --> OSModules
    ArchCheck --> ArchModules
    ArchCheck --> ISALL
    FeatureCheck --> FeatureModules
    FeatureCheck --> DeviceLL
    BitsCheck --> Universal
    DebugCheck --> Universal
    
    Universal --> Linker["LLVM Linker<br/>get_initmod_*()"]
    OSModules --> Linker
    ArchModules --> Linker
    FeatureModules --> Linker
    MathLL --> Linker
    ISALL --> Linker
    DeviceLL --> Linker
    
    Linker --> Result["Linked Runtime<br/>for Target"]
```

**Runtime Module Declaration Macros:**

The build system uses macros to declare which runtime modules are available:
- `DECLARE_CPP_INITMOD(mod)`: 32/64-bit, debug/release C++ module [src/LLVM_Runtime_Linker.cpp:96-101]()
- `DECLARE_LL_INITMOD(mod)`: LLVM bitcode module [src/LLVM_Runtime_Linker.cpp:108-109]()
- `DECLARE_NO_INITMOD(mod)`: Module not compiled in this build [src/LLVM_Runtime_Linker.cpp:46-58]()

**Selection Examples:**

| Target Configuration | Selected Runtime Modules |
|---------------------|-------------------------|
| `x86-64-linux` | `posix_*`, `linux_*`, `x86_cpu_features`, `x86.ll`, `posix_math.ll` |
| `x86-64-windows` | `windows_*`, `x86_cpu_features`, `x86.ll`, `win32_math.ll` |
| `arm-64-osx` | `osx_*`, `posix_*`, `aarch64_cpu_features`, `aarch64.ll`, `posix_math.ll` |
| `x86-64-linux-cuda` | + `cuda`, `windows_cuda` (if Windows), `ptx_dev.ll`, `ptx_compute_*.ll` |
| `arm-64-android-opencl` | `android_*`, `linux_*`, `aarch64_cpu_features`, `opencl`, `aarch64.ll` |
| `hexagon-32` | `qurt_*`, `hexagon_cpu_features`, `hexagon_host`, `hvx_128.ll` |

**Sources:** [src/LLVM_Runtime_Linker.cpp:12-336](), [Makefile:819-958]()

---

## Target Queries and Device API Mapping

The Target provides methods to query capabilities and determine which device APIs are available.

```mermaid
graph LR
    Target["Target Object"]
    
    Target --> HasGPU["has_gpu_feature()<br/>returns true if CUDA,<br/>OpenCL, Metal,<br/>D3D12Compute, or Vulkan"]
    
    Target --> SupportsType["supports_type(Type, DeviceAPI)<br/>checks if type supported<br/>on device"]
    
    Target --> SupportsDevice["supports_device_api(DeviceAPI)<br/>checks if API available"]
    
    Target --> GetRequired["get_required_device_api()<br/>returns DeviceAPI<br/>if features require one"]
    
    Target --> GetCudaCap["get_cuda_capability_lower_bound()<br/>returns min CUDA capability"]
    
    Target --> GetVulkanCap["get_vulkan_capability_lower_bound()<br/>returns min Vulkan version"]
    
    Target --> NaturalVecSize["natural_vector_size(Type)<br/>returns estimated<br/>SIMD width"]
```

**Device API to Feature Mapping:**

The function `target_feature_for_device_api()` maps device APIs to required features:

| Device API | Required Feature | Code Location |
|-----------|-----------------|---------------|
| `DeviceAPI::CUDA` | `Target::CUDA` | [src/Target.cpp:1365]() |
| `DeviceAPI::OpenCL` | `Target::OpenCL` | [src/Target.cpp:1367]() |
| `DeviceAPI::Metal` | `Target::Metal` | [src/Target.cpp:1373]() |
| `DeviceAPI::Vulkan` | `Target::Vulkan` | [src/Target.cpp:1369]() |
| `DeviceAPI::D3D12Compute` | `Target::D3D12Compute` | [src/Target.cpp:1371]() |
| `DeviceAPI::WebGPU` | `Target::WebGPU` | [src/Target.cpp:1375]() |
| `DeviceAPI::Hexagon` | `Target::HVX` or arch=Hexagon | [src/Target.cpp:1377]() |

**Type Support Examples:**

```mermaid
graph TB
    QueryType["supports_type(Type, DeviceAPI)"]
    
    QueryType --> CheckFloat64["Float64?"]
    CheckFloat64 -->|Yes| CheckDevice["Check device"]
    CheckDevice -->|OpenCL| CheckCLDoubles["has_feature(CLDoubles)?"]
    CheckDevice -->|Vulkan| CheckVulkanF64["has_feature(VulkanFloat64)?"]
    CheckDevice -->|Host| AllowF64["Allowed"]
    
    QueryType --> CheckInt64["Int64/UInt64?"]
    CheckInt64 -->|Yes| CheckDevice2["Check device"]
    CheckDevice2 -->|OpenCL| CheckCLAtomic64["has_feature(CLAtomics64)?<br/>if atomic"]
    CheckDevice2 -->|Vulkan| CheckVulkanI64["has_feature(VulkanInt64)?"]
    CheckDevice2 -->|Host| AllowI64["Allowed"]
    
    QueryType --> CheckFloat16["Float16?"]
    CheckFloat16 -->|Yes| CheckDevice3["Check device"]
    CheckDevice3 -->|OpenCL| CheckCLHalf["has_feature(CLHalf)?"]
    CheckDevice3 -->|Vulkan| CheckVulkanF16["has_feature(VulkanFloat16)?"]
    CheckDevice3 -->|Host| CheckF16C["has_feature(F16C) or<br/>has_feature(ARMFp16)?"]
```

**Sources:** [src/Target.h:252-277](), [src/Target.cpp:930-1055](), [src/Target.cpp:1361-1384]()

---

## Cross-Compilation and Target Validation

The Target system supports cross-compilation by allowing specification of targets different from the host, with validation to ensure feature compatibility.

### Target String Examples

```
# Host detection (fills in all fields)
host

# Basic cross-compilation
x86-64-linux
arm-32-android
wasm-32-wasmrt

# With processor tuning
x86-64-linux-tune_znver4
x86-64-windows-tune_generic

# With features
x86-64-linux-avx2-fma-f16c
arm-64-ios-metal
x86-64-windows-cuda-cuda_capability_80
arm-64-android-opencl-cl_half

# Complex example
x86-64-linux-tune_znver4-avx512-avx512_zen4-fma-debug-profile
```

### Feature Validation

The `validate_features()` method checks for incompatible feature combinations:

```mermaid
graph TB
    Validate["validate_features()<br/>(Target.cpp:1047-1259)"]
    
    Validate --> CheckArch["Verify arch-specific<br/>features match arch"]
    Validate --> CheckOS["Verify OS-specific<br/>features match OS"]
    Validate --> CheckConflicts["Check for conflicting<br/>features"]
    Validate --> CheckDeps["Check feature<br/>dependencies"]
    
    CheckArch --> ArchErrors["Error if ARM features<br/>on X86, etc."]
    CheckOS --> OSErrors["Error if Metal on<br/>non-Apple OS, etc."]
    CheckConflicts --> ConflictErrors["Error if CUDA +<br/>OpenCL + Metal, etc."]
    CheckDeps --> DepErrors["Error if AVX512<br/>without AVX2, etc."]
    
    ArchErrors --> UserError["user_error with<br/>descriptive message"]
    OSErrors --> UserError
    ConflictErrors --> UserError
    DepErrors --> UserError
```

**Common Validation Errors:**

| Invalid Configuration | Error Message |
|----------------------|---------------|
| ARM feature on X86 | "Feature X is only available on ARM targets" |
| Multiple GPU APIs | "Cannot enable both Feature X and Feature Y" |
| Metal on non-Apple | "Metal is only available on Apple platforms" |
| AVX512 without AVX2 | "AVX512 requires AVX2" |
| 32-bit with LargeBuffers | "LargeBuffers requires a 64-bit target" |

**Sources:** [src/Target.cpp:1047-1259]()

---

## Target in Build System

The Makefile and CMake systems use Target specifications to determine compilation flags and runtime module selection.

### Makefile Target Variables

```mermaid
graph LR
    EnvVars["Environment Variables"]
    
    EnvVars --> HL_TARGET["HL_TARGET<br/>(for AOT compilation)"]
    EnvVars --> HL_JIT_TARGET["HL_JIT_TARGET<br/>(for JIT execution)"]
    
    HL_TARGET --> DefaultHost["Defaults to 'host'<br/>if not set"]
    HL_JIT_TARGET --> DefaultHost2["Defaults to 'host'<br/>if not set"]
    
    DefaultHost --> Makefile["Makefile Target<br/>Selection"]
    DefaultHost2 --> Makefile
    
    Makefile --> LLVM_COMPONENTS["LLVM_COMPONENTS<br/>llvm-config --components"]
    LLVM_COMPONENTS --> WITH_FLAGS["WITH_X86, WITH_ARM,<br/>WITH_HEXAGON, etc."]
    
    WITH_FLAGS --> CXX_FLAGS["CXX_FLAGS additions<br/>-DWITH_X86, -DWITH_ARM"]
    WITH_FLAGS --> RuntimeCompile["Runtime Module<br/>Compilation Rules"]
    
    RuntimeCompile --> RUNTIME_TRIPLE["RUNTIME_TRIPLE_32/64<br/>for clang -target"]
```

**Makefile Target Detection:**
- LLVM component detection: [Makefile:64-186]()
- WITH_* flags based on components: [Makefile:122-136]()
- Runtime triple definitions: [Makefile:1076-1096]()
- Feature flags propagation: [Makefile:144-222]()

**CMake Target Handling:**
- LLVM backend iteration: [src/CMakeLists.txt:498-507]()
- Conditional compilation definitions: [src/CMakeLists.txt:519-524]()
- Initmod target generation: [src/runtime/CMakeLists.txt]()

**Sources:** [Makefile:122-186](), [Makefile:1076-1178](), [src/CMakeLists.txt:498-524]()

---

## Target Capabilities and Natural Vector Sizes

The Target system provides heuristics for determining appropriate vector widths based on architecture and enabled features.

```mermaid
graph TB
    NaturalVec["natural_vector_size(Type)<br/>(Target.cpp:1261-1363)"]
    
    NaturalVec --> CheckArch["Check Target.arch"]
    
    CheckArch --> X86Path["X86"]
    CheckArch --> ARMPath["ARM"]
    CheckArch --> WasmPath["WebAssembly"]
    CheckArch --> HexPath["Hexagon"]
    CheckArch --> OtherPath["Other"]
    
    X86Path --> X86Features["Check Features"]
    X86Features --> HasAVX512["AVX512?"]
    HasAVX512 -->|Yes| Vec512["512 bits<br/>(64 bytes)"]
    HasAVX512 -->|No| HasAVX2["AVX2?"]
    HasAVX2 -->|Yes| Vec256["256 bits<br/>(32 bytes)"]
    HasAVX2 -->|No| HasAVX["AVX?"]
    HasAVX -->|Yes| Vec256
    HasAVX -->|No| HasSSE41["SSE41?"]
    HasSSE41 -->|Yes| Vec128["128 bits<br/>(16 bytes)"]
    HasSSE41 -->|No| Vec128
    
    ARMPath --> ARMBits["Check bits"]
    ARMBits --> ARM64["64-bit?"]
    ARM64 -->|Yes| CheckSVE["SVE/SVE2?"]
    CheckSVE -->|Yes| VecVariable["variable<br/>(use vector_bits)"]
    CheckSVE -->|No| Vec128ARM["128 bits"]
    ARM64 -->|No| CheckNEON["NoNEON?"]
    CheckNEON -->|Yes| VecScalar["scalar"]
    CheckNEON -->|No| Vec128ARM2["128 bits"]
    
    HexPath --> HVXCheck["HVX enabled?"]
    HVXCheck -->|Yes| Vec1024["1024 bits<br/>(128 bytes)"]
    HVXCheck -->|No| VecScalar2["scalar"]
    
    WasmPath --> WasmSIMD["WasmSimd128?"]
    WasmSIMD -->|Yes| Vec128W["128 bits"]
    WasmSIMD -->|No| VecScalarW["scalar"]
```

**Natural Vector Size Table:**

| Architecture | Features | Vector Width | Bytes |
|--------------|----------|--------------|-------|
| X86-64 | AVX512 | 512 bits | 64 |
| X86-64 | AVX2 or AVX | 256 bits | 32 |
| X86-64 | SSE41 (default) | 128 bits | 16 |
| ARM-64 | SVE/SVE2 | Variable | `vector_bits / 8` |
| ARM-64 | Default (NEON) | 128 bits | 16 |
| ARM-32 | NEON | 128 bits | 16 |
| ARM-32 | NoNEON | Scalar | 1 |
| Hexagon | HVX | 1024 bits | 128 |
| WebAssembly | WasmSimd128 | 128 bits | 16 |
| WebAssembly | MVP only | Scalar | 1 |
| RISC-V | RVV | Variable | `vector_bits / 8` |

**Sources:** [src/Target.cpp:1261-1363]()

---

## Integration with Lower and Code Generation

The lowering pipeline and code generation backends query the Target extensively to make architecture-specific decisions.

```mermaid
graph TB
    Pipeline["Halide Pipeline"]
    
    Pipeline --> Lower["lower_impl()<br/>(Lower.cpp:137-637)"]
    
    Lower --> TargetChecks["Target-based Decisions"]
    
    TargetChecks --> GPUCheck["target.has_gpu_feature()?"]
    GPUCheck -->|Yes| GPUPasses["canonicalize_gpu_vars<br/>select_gpu_api<br/>inject_host_dev_buffer_copies<br/>fuse_gpu_thread_loops<br/>inject_gpu_offload"]
    
    TargetChecks --> HexCheck["target.arch == Hexagon ||<br/>target.has_feature(HVX)?"]
    HexCheck -->|Yes| HexPasses["inject_hexagon_rpc<br/>HexagonOffload"]
    
    TargetChecks --> FuzzCheck["target.has_feature(FuzzFloatStores)?"]
    FuzzCheck -->|Yes| FuzzPass["fuzz_float_stores"]
    
    TargetChecks --> ProfileCheck["target.has_feature(Profile)?"]
    ProfileCheck -->|Yes| ProfilePass["inject_profiling"]
    
    TargetChecks --> CUDACheck["target.has_feature(CUDA)?"]
    CUDACheck -->|Yes| WarpPass["lower_warp_shuffles"]
    
    TargetChecks --> AVX512Check["target.has_feature(AVX512_SapphireRapids)?"]
    AVX512Check -->|Yes| TilePass["extract_tile_operations"]
    
    GPUPasses --> CodeGen["Code Generation"]
    HexPasses --> CodeGen
    FuzzPass --> CodeGen
    ProfilePass --> CodeGen
    WarpPass --> CodeGen
    TilePass --> CodeGen
    
    CodeGen --> BackendSelect["Backend Selection"]
    
    BackendSelect --> LLVM["CodeGen_LLVM_*<br/>(target.arch)"]
    BackendSelect --> GPUDev["CodeGen_GPU_Dev_*<br/>(target features)"]
```

**Lower.cpp Target Usage:**
- GPU feature detection: [src/Lower.cpp:250-253](), [291-295](), [366-371]()
- Hexagon offload: [src/Lower.cpp:485-492]()
- CUDA-specific: [src/Lower.cpp:424-428]()
- Feature flags: [src/Lower.cpp:404-408](), [418-422](), [437-441]()
- Runtime compilation: [src/Lower.cpp:494-501]()

**Sources:** [src/Lower.cpp:137-637]()

---

# Page: Runtime Module Compilation and Linking

# Runtime Module Compilation and Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [apps/CMakeLists.txt](apps/CMakeLists.txt)
- [apps/cuda_mat_mul/CMakeLists.txt](apps/cuda_mat_mul/CMakeLists.txt)
- [apps/hannk/cmake/superbuild/CMakeLists.txt](apps/hannk/cmake/superbuild/CMakeLists.txt)
- [cmake/BundleStatic.cmake](cmake/BundleStatic.cmake)
- [cmake/FindNodeJS.cmake](cmake/FindNodeJS.cmake)
- [cmake/FindV8.cmake](cmake/FindV8.cmake)
- [cmake/HalideGeneratorHelpers.cmake](cmake/HalideGeneratorHelpers.cmake)
- [cmake/HalideTargetHelpers.cmake](cmake/HalideTargetHelpers.cmake)
- [packaging/CMakeLists.txt](packaging/CMakeLists.txt)
- [python_bindings/src/halide/halide_/PyEnums.cpp](python_bindings/src/halide/halide_/PyEnums.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/CodeGen_WebAssembly.cpp](src/CodeGen_WebAssembly.cpp)
- [src/LLVM_Runtime_Linker.cpp](src/LLVM_Runtime_Linker.cpp)
- [src/Lower.cpp](src/Lower.cpp)
- [src/Target.cpp](src/Target.cpp)
- [src/Target.h](src/Target.h)
- [src/WasmExecutor.cpp](src/WasmExecutor.cpp)
- [src/autoschedulers/CMakeLists.txt](src/autoschedulers/CMakeLists.txt)
- [src/runtime/CMakeLists.txt](src/runtime/CMakeLists.txt)
- [src/runtime/HalideRuntime.h](src/runtime/HalideRuntime.h)
- [src/runtime/wasm_math.ll](src/runtime/wasm_math.ll)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/generator/CMakeLists.txt](test/generator/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tutorial/CMakeLists.txt](tutorial/CMakeLists.txt)

</details>



This page describes how Halide's runtime components are compiled at build time and linked into generated code. The runtime provides platform-specific implementations of core services (memory allocation, threading, device interfaces) that generated Halide pipelines depend on.

For information about the runtime API and its usage in generated code, see [Core Runtime and Buffer API](#7.1). For target architecture configuration that determines which runtime modules are selected, see [Target Architecture System](#2.2).

## Purpose and Scope

Halide's runtime is a collection of C++ and LLVM bitcode modules that provide platform-specific implementations of essential services. At Halide build time, these modules are:

1. Compiled to LLVM bitcode with specific target configurations
2. Embedded into the Halide compiler binary as C++ byte arrays
3. Selected and linked into user pipelines based on the target architecture

This page covers the build-time compilation of runtime modules and their embedding into `libHalide`, not the runtime-time execution behavior.

## Runtime Module Categories

Halide organizes runtime modules into three categories based on their implementation language and compilation path:

| Category | File Extension | Compilation Target | Examples |
|----------|---------------|-------------------|----------|
| C++ Runtime Modules | `.cpp` | LLVM Bitcode (4 variants: 32/64-bit × debug/release) | `cuda.cpp`, `opencl.cpp`, `posix_threads.cpp` |
| LLVM Runtime Modules | `.ll` | LLVM Bitcode | `x86.ll`, `arm.ll`, `posix_math.ll` |
| Pre-compiled Bitcode | `.bc` | LLVM Bitcode (used as-is) | `libdevice.compute_*.bc` (CUDA device library) |

**Sources:** [Makefile:819-933](), [src/runtime/CMakeLists.txt:8-145]()

## Runtime Module Lifecycle

```mermaid
graph TD
    CPP["C++ Runtime Sources<br/>(runtime/*.cpp)"]
    LL["LLVM IR Sources<br/>(runtime/*.ll)"]
    BC["Pre-compiled Bitcode<br/>(*.bc)"]
    
    CPP --> CLANG["Clang Compilation<br/>-emit-llvm -ffreestanding"]
    LL --> LLVMAS["llvm-as"]
    
    CLANG --> BC32["32-bit Bitcode"]
    CLANG --> BC64["64-bit Bitcode"]
    CLANG --> BC32D["32-bit Debug Bitcode"]
    CLANG --> BC64D["64-bit Debug Bitcode"]
    
    LLVMAS --> BCLL["LLVM Bitcode"]
    
    BC32 --> BIN2CPP["binary2cpp Tool"]
    BC64 --> BIN2CPP
    BC32D --> BIN2CPP
    BC64D --> BIN2CPP
    BCLL --> BIN2CPP
    BC --> BIN2CPP
    
    BIN2CPP --> OBJFILE["C++ Object File<br/>halide_internal_initmod_*"]
    
    OBJFILE --> LIBHALIDE["libHalide.a / libHalide.so<br/>(Compiler Binary)"]
    
    LIBHALIDE --> CODEGEN["CodeGen_LLVM<br/>(Code Generation)"]
    
    CODEGEN --> LINKER["LLVM_Runtime_Linker<br/>(Target-Based Selection)"]
    
    LINKER --> USERMOD["User Pipeline Module<br/>(JIT or AOT)"]
    
    style CPP fill:#f9f9f9
    style LL fill:#f9f9f9
    style BC fill:#f9f9f9
    style BIN2CPP fill:#e8e8e8
    style LIBHALIDE fill:#d0d0d0
    style LINKER fill:#e8e8e8
```

**Runtime Module Compilation and Embedding Pipeline**

This diagram shows how runtime modules are compiled at Halide build time and embedded into the compiler for later linking into user code.

**Sources:** [Makefile:949-1244](), [tools/CMakeLists.txt:8-9](), [src/CMakeLists.txt:432-434]()

## C++ Runtime Module Compilation

C++ runtime modules are compiled with special flags to produce freestanding bitcode suitable for embedding in generated code.

### Compilation Configuration

The runtime is compiled with platform-agnostic target triples and strict compiler flags:

```mermaid
graph LR
    SRC["runtime/cuda.cpp"]
    
    SRC --> T32["Target: i386-unknown-unknown-unknown<br/>Flags: -m32 -DBITS_32"]
    SRC --> T64["Target: x86_64-unknown-unknown-unknown<br/>Flags: -m64 -DBITS_64"]
    
    T32 --> D32["cuda_32.bc"]
    T32 --> R32["cuda_32_debug.bc"]
    T64 --> D64["cuda_64.bc"]
    T64 --> R64["cuda_64_debug.bc"]
    
    style SRC fill:#f9f9f9
    style T32 fill:#e8e8e8
    style T64 fill:#e8e8e8
```

**Four Compilation Variants per C++ Runtime Module**

Each C++ runtime module is compiled four times with different bit-width and debug settings.

**Sources:** [Makefile:1076-1097](), [Makefile:1098-1124]()

### Runtime Compilation Flags

The `RUNTIME_CXX_FLAGS` specify a freestanding environment without standard library dependencies:

| Flag | Purpose |
|------|---------|
| `-ffreestanding` | No hosted environment (no stdlib) |
| `-fno-blocks` | Disable Apple blocks extension |
| `-fno-exceptions` | No C++ exception support |
| `-fno-unwind-tables` | No stack unwinding metadata |
| `-fno-vectorize` | Disable auto-vectorization (Halide controls this) |
| `-fno-threadsafe-statics` | Skip thread-safe static initialization guards |
| `-fno-rtti` | No runtime type information |
| `-fno-jump-tables` | Avoid jump tables for switch statements |

**Sources:** [Makefile:1098-1124](), [src/runtime/CMakeLists.txt:163-200]()

### Platform-Specific Runtime Triples

Windows and WebGPU require special target triples to handle ABI differences:

| Platform | 32-bit Triple | 64-bit Triple |
|----------|---------------|---------------|
| Generic | `i386-unknown-unknown-unknown` | `x86_64-unknown-unknown-unknown` |
| Windows x86 | `i386-unknown-windows-unknown` | `x86_64-unknown-windows-unknown` |
| Windows ARM | `arm-unknown-windows-unknown` | `aarch64-unknown-windows-unknown` |
| WebGPU | `wasm32-unknown-unknown-unknown` | `wasm64-unknown-unknown-unknown` |

**Sources:** [Makefile:1078-1096](), [src/runtime/CMakeLists.txt:126-145]()

## binary2cpp Embedding Tool

The `binary2cpp` tool converts compiled bitcode into C++ source files that declare byte arrays:

```mermaid
graph LR
    BC["cuda_64.bc<br/>(LLVM Bitcode)"]
    
    BC --> B2C["binary2cpp<br/>halide_internal_initmod_cuda_64"]
    
    B2C --> CPP["Generated C++:<br/>unsigned char halide_internal_initmod_cuda_64[]<br/>int halide_internal_initmod_cuda_64_length"]
    
    CPP --> OBJ["initmod.cuda_64.o"]
    
    OBJ --> LIB["libHalide.a"]
    
    style BC fill:#f9f9f9
    style B2C fill:#e8e8e8
    style CPP fill:#f0f0f0
```

**binary2cpp Conversion Process**

The tool reads binary data and emits C++ array declarations with symbol names following the `halide_internal_initmod_*` pattern.

**Sources:** [tools/CMakeLists.txt:8-9](), [Makefile:949-958]()

### Generated Symbol Format

Each embedded module produces two symbols:

```cpp
extern "C" unsigned char halide_internal_initmod_<module>[];
extern "C" int halide_internal_initmod_<module>_length;
```

For example, the CUDA runtime compiled for 64-bit creates:
- `halide_internal_initmod_cuda_64[]` - byte array containing bitcode
- `halide_internal_initmod_cuda_64_length` - size of the array

**Sources:** [src/LLVM_Runtime_Linker.cpp:33-44]()

## Runtime Linking Architecture

The `LLVM_Runtime_Linker` module provides functions to retrieve embedded runtime modules and link them into user pipelines based on target configuration.

```mermaid
graph TD
    TARGET["Target Configuration<br/>(OS, Arch, Bits, Features)"]
    
    TARGET --> CODEGEN["CodeGen_LLVM::compile_module()"]
    
    CODEGEN --> SELECT["LLVM_Runtime_Linker<br/>get_initmod_<module>()"]
    
    SELECT --> LOOKUP["Runtime Module Lookup"]
    
    LOOKUP --> CPP["C++ Runtime<br/>(bits_64, debug flags)"]
    LOOKUP --> LL["LLVM Runtime<br/>(architecture)"]
    LOOKUP --> COND["Conditional Runtime<br/>(feature flags)"]
    
    CPP --> PARSE["parse_bitcode_file()"]
    LL --> PARSE
    COND --> PARSE
    
    PARSE --> MODULE["llvm::Module"]
    
    MODULE --> LINK["Link into User Module"]
    
    style TARGET fill:#f9f9f9
    style SELECT fill:#e8e8e8
    style PARSE fill:#d0d0d0
```

**Runtime Module Selection and Linking**

The linker selects appropriate runtime modules based on target properties and links them into the user's LLVM module.

**Sources:** [src/LLVM_Runtime_Linker.cpp:1-31](), [src/CodeGen_LLVM.cpp]()

### Runtime Module Declaration Macros

The linker uses preprocessor macros to declare accessor functions for embedded modules:

| Macro | Purpose | Variants |
|-------|---------|----------|
| `DECLARE_CPP_INITMOD(mod)` | C++ runtime with 4 variants (32/64 × debug/release) | 4 bitcode files |
| `DECLARE_CPP_INITMOD_64(mod)` | C++ runtime, 64-bit only | 2 bitcode files |
| `DECLARE_LL_INITMOD(mod)` | LLVM hand-written runtime | 1 bitcode file |
| `DECLARE_NO_INITMOD(mod)` | Stub for unsupported targets | 0 (error message) |

**Sources:** [src/LLVM_Runtime_Linker.cpp:33-110]()

### Universal Runtime Modules

These runtime modules are declared for all targets:

```cpp
// Universal CPP Initmods (alphabetically)
DECLARE_CPP_INITMOD(alignment_128)
DECLARE_CPP_INITMOD(alignment_32)
DECLARE_CPP_INITMOD(alignment_64)
DECLARE_CPP_INITMOD(allocation_cache)
DECLARE_CPP_INITMOD(cache)
DECLARE_CPP_INITMOD(cuda)
DECLARE_CPP_INITMOD(device_interface)
DECLARE_CPP_INITMOD(errors)
DECLARE_CPP_INITMOD(halide_buffer_t)
DECLARE_CPP_INITMOD(opencl)
DECLARE_CPP_INITMOD(posix_threads)
DECLARE_CPP_INITMOD(metal)
// ... many more
```

**Sources:** [src/LLVM_Runtime_Linker.cpp:112-192]()

### Conditional Runtime Modules

Architecture and feature-specific runtime modules are conditionally compiled:

```mermaid
graph TD
    COND["Conditional Compilation<br/>#ifdef WITH_*"]
    
    COND --> ARM["#ifdef WITH_ARM<br/>DECLARE_LL_INITMOD(arm)<br/>DECLARE_LL_INITMOD(arm_no_neon)"]
    COND --> X86["#ifdef WITH_X86<br/>DECLARE_LL_INITMOD(x86)<br/>DECLARE_LL_INITMOD(x86_avx)"]
    COND --> AARCH64["#ifdef WITH_AARCH64<br/>DECLARE_LL_INITMOD(aarch64)"]
    COND --> NVPTX["#ifdef WITH_NVPTX<br/>DECLARE_LL_INITMOD(ptx_dev)<br/>DECLARE_LL_INITMOD(ptx_compute_*)"]
    COND --> METAL["#ifdef WITH_METAL<br/>DECLARE_CPP_INITMOD(metal_objc_arm)<br/>DECLARE_CPP_INITMOD(metal_objc_x86)"]
    
    ARM --> STUB1["#else<br/>DECLARE_NO_INITMOD(arm)"]
    X86 --> STUB2["#else<br/>DECLARE_NO_INITMOD(x86)"]
    
    style COND fill:#f9f9f9
    style STUB1 fill:#ffe0e0
    style STUB2 fill:#ffe0e0
```

**Target-Specific Runtime Module Declarations**

Modules are declared only when the corresponding target support is enabled during Halide's build.

**Sources:** [src/LLVM_Runtime_Linker.cpp:199-334]()

## Build System Integration

### Makefile Runtime Rules

The Makefile defines pattern rules for compiling runtime modules:

```makefile
# Generic 32-bit C++ runtime
$(BUILD_DIR)/initmod.%_32.ll: $(SRC_DIR)/runtime/%.cpp
    $(CLANG) $(RUNTIME_CXX_FLAGS) -m32 -target $(RUNTIME_TRIPLE_32) \
             -DCOMPILING_HALIDE_RUNTIME -DBITS_32 -emit-llvm -S $< -o $@

# Generic 64-bit C++ runtime
$(BUILD_DIR)/initmod.%_64.ll: $(SRC_DIR)/runtime/%.cpp
    $(CLANG) $(RUNTIME_CXX_FLAGS) -m64 -target $(RUNTIME_TRIPLE_64) \
             -DCOMPILING_HALIDE_RUNTIME -DBITS_64 -emit-llvm -S $< -o $@

# Windows-specific variants
$(BUILD_DIR)/initmod.windows_%_x86_32.ll: $(SRC_DIR)/runtime/windows_%_x86.cpp
    $(CLANG) $(RUNTIME_CXX_FLAGS) -m32 -target $(RUNTIME_TRIPLE_WIN_X86_32) \
             -DCOMPILING_HALIDE_RUNTIME -DBITS_32 -emit-llvm -S $< -o $@
```

**Sources:** [Makefile:1126-1244]()

### CMake Runtime Integration

CMake uses custom functions to compile and embed runtime modules:

```mermaid
graph TD
    SRC["src/runtime/CMakeLists.txt"]
    
    SRC --> LISTS["RUNTIME_CPP list<br/>RUNTIME_LL list"]
    
    LISTS --> LOOP["foreach(component)"]
    
    LOOP --> COMPILE["_Halide_add_bitcode_library()"]
    
    COMPILE --> BC["component.bc"]
    
    BC --> EMBED["_Halide_embed_bitcode()"]
    
    EMBED --> OBJ["initmod.component.o"]
    
    OBJ --> TARGET["Halide::initmod<br/>(OBJECT library)"]
    
    TARGET --> LINK["target_link_libraries(Halide PRIVATE Halide::initmod)"]
    
    style SRC fill:#f9f9f9
    style COMPILE fill:#e8e8e8
    style EMBED fill:#e8e8e8
```

**CMake Runtime Build Flow**

CMake helper functions compile runtime sources to bitcode, embed them using `binary2cpp`, and collect them into the `Halide::initmod` object library.

**Sources:** [src/runtime/CMakeLists.txt:147-325](), [src/CMakeLists.txt:432-434]()

### Runtime Build Targets

The CMake build creates an interface target that aggregates all runtime modules:

```cmake
add_library(Halide_initmod OBJECT)
add_library(Halide::initmod ALIAS Halide_initmod)

# Add each compiled and embedded runtime module
foreach(component IN LISTS RUNTIME_CPP)
    target_sources(Halide_initmod PRIVATE ${BUILD_DIR}/initmod.${component}_32.o)
    target_sources(Halide_initmod PRIVATE ${BUILD_DIR}/initmod.${component}_64.o)
    # ... debug variants
endforeach()

# Link into main Halide library
target_link_libraries(Halide PRIVATE "$<BUILD_LOCAL_INTERFACE:Halide::initmod>")
```

**Sources:** [src/runtime/CMakeLists.txt:378-386](), [src/CMakeLists.txt:433]()

## Runtime Module Organization

The runtime modules are organized by functionality:

| Category | Example Modules | Purpose |
|----------|----------------|---------|
| Platform Detection | `*_cpu_features.cpp` | Detect CPU capabilities (AVX, NEON, SVE) |
| Memory Management | `posix_allocator.cpp`, `alignment_*.cpp` | Platform-specific malloc/free |
| Threading | `posix_threads.cpp`, `windows_threads.cpp` | Thread pool implementation |
| I/O | `posix_io.cpp`, `windows_io.cpp`, `android_io.cpp` | File operations |
| Device APIs | `cuda.cpp`, `opencl.cpp`, `metal.cpp`, `vulkan.cpp` | GPU runtime interfaces |
| Math Libraries | `posix_math.ll`, `win32_math.ll` | Floating-point math functions |
| Architecture Code | `x86.ll`, `arm.ll`, `aarch64.ll` | Architecture-specific optimizations |
| Profiling | `profiler.cpp`, `tracing.cpp` | Performance instrumentation |

**Sources:** [Makefile:819-916](), [src/runtime/CMakeLists.txt:8-108]()

## Header File Embedding

Runtime header files are also embedded into the Halide compiler:

```mermaid
graph LR
    HDR["HalideRuntime.h"]
    
    HDR --> B2C["binary2cpp<br/>halide_c_template_HalideRuntime_h"]
    
    B2C --> OBJ["initmod.HalideRuntime_h.o"]
    
    OBJ --> LIB["libHalide.a"]
    
    LIB --> EXTRACT["Module::compile()<br/>emit headers"]
    
    EXTRACT --> OUTPUT["Generated .h files"]
    
    style HDR fill:#f9f9f9
    style B2C fill:#e8e8e8
```

**Runtime Header Embedding**

Runtime headers are embedded so the compiler can emit them alongside generated code without filesystem dependencies.

**Sources:** [Makefile:935-947](), [src/runtime/CMakeLists.txt:388-403]()

### Embedded Headers

| Header | Symbol Name | Purpose |
|--------|-------------|---------|
| `HalideRuntime.h` | `halide_c_template_HalideRuntime_h` | Main runtime API declarations |
| `HalideRuntimeCuda.h` | `halide_c_template_HalideRuntimeCuda_h` | CUDA-specific API |
| `HalideRuntimeOpenCL.h` | `halide_c_template_HalideRuntimeOpenCL_h` | OpenCL-specific API |
| `HalideRuntimeMetal.h` | `halide_c_template_HalideRuntimeMetal_h` | Metal-specific API |
| `HalideRuntimeVulkan.h` | `halide_c_template_HalideRuntimeVulkan_h` | Vulkan-specific API |
| `HalideBuffer.h` | `halide_c_template_HalideBuffer_h` | C++ buffer helper |

**Sources:** [Makefile:935-947](), [src/runtime/CMakeLists.txt:388-403]()

## Template File Embedding

C code generation templates are embedded similarly:

```cpp
DECLARE_INITMOD(CodeGen_C_prologue)
DECLARE_INITMOD(CodeGen_C_vectors)
```

These templates provide code snippets for the C++ backend code generator to emit vector operation implementations.

**Sources:** [Makefile:630-632](), [src/CMakeLists.txt:440-449]()

## Summary

The runtime module compilation and linking system enables Halide to:

1. **Compile once, use many times**: Runtime modules are compiled during Halide's build and embedded as data
2. **Support multiple configurations**: Each module has variants for 32/64-bit and debug/release
3. **Select at compile time**: The linker chooses appropriate modules based on target features
4. **Work without filesystem**: All runtime code is embedded in `libHalide` as byte arrays
5. **Maintain modularity**: Platform-specific code is isolated in separate modules

The key components are:
- **binary2cpp**: Converts bitcode to C++ arrays
- **LLVM_Runtime_Linker**: Selects and parses embedded modules
- **RUNTIME_CXX_FLAGS**: Ensures freestanding, portable bitcode
- **Conditional compilation**: Enables/disables target-specific modules

**Sources:** [Makefile:819-1244](), [src/LLVM_Runtime_Linker.cpp:1-334](), [src/runtime/CMakeLists.txt:1-403](), [tools/CMakeLists.txt:8-9]()

---

# Page: Frontend API

# Frontend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AllocationBoundsInference.cpp](src/AllocationBoundsInference.cpp)
- [src/Bounds.cpp](src/Bounds.cpp)
- [src/Bounds.h](src/Bounds.h)
- [src/BoundsInference.cpp](src/BoundsInference.cpp)
- [src/Func.cpp](src/Func.cpp)
- [src/Func.h](src/Func.h)
- [src/Function.cpp](src/Function.cpp)
- [src/Function.h](src/Function.h)
- [src/Generator.cpp](src/Generator.cpp)
- [src/Generator.h](src/Generator.h)
- [src/Module.cpp](src/Module.cpp)
- [src/Module.h](src/Module.h)
- [src/Pipeline.cpp](src/Pipeline.cpp)
- [src/Pipeline.h](src/Pipeline.h)
- [src/Schedule.cpp](src/Schedule.cpp)
- [src/Schedule.h](src/Schedule.h)
- [src/ScheduleFunctions.cpp](src/ScheduleFunctions.cpp)
- [src/StorageFlattening.cpp](src/StorageFlattening.cpp)
- [src/WrapCalls.cpp](src/WrapCalls.cpp)
- [src/WrapCalls.h](src/WrapCalls.h)
- [test/correctness/bounds_query_respects_specialize_fail.cpp](test/correctness/bounds_query_respects_specialize_fail.cpp)
- [test/generator/metadata_tester_aottest.cpp](test/generator/metadata_tester_aottest.cpp)
- [test/generator/metadata_tester_generator.cpp](test/generator/metadata_tester_generator.cpp)
- [test/generator/stubtest_aottest.cpp](test/generator/stubtest_aottest.cpp)
- [test/generator/stubtest_generator.cpp](test/generator/stubtest_generator.cpp)
- [test/generator/stubtest_jittest.cpp](test/generator/stubtest_jittest.cpp)
- [test/generator/stubuser_aottest.cpp](test/generator/stubuser_aottest.cpp)
- [test/generator/stubuser_generator.cpp](test/generator/stubuser_generator.cpp)

</details>



The Frontend API is the primary user-facing programming interface for Halide. It provides abstractions that allow users to define computations (algorithms) separately from how they execute (schedules). This document covers the core components and usage patterns of Halide's Frontend API. For information about the internal IR representation, see [IR and Optimization](#4), and for details about code generation, see [Code Generation](#5).

## Core Components of the Frontend API

The Frontend API consists of several key classes that work together to define, schedule, and execute Halide programs:

```mermaid
classDiagram
    class Func {
        +Function func
        +operator()
        +define()
        +realize()
        +compute_root()
        +store_root()
        +parallel()
        +vectorize()
        +unroll()
    }
    
    class Function {
        -contents: FunctionContents
        +name()
        +args()
        +values()
        +update_args()
        +update_values()
        +has_update_definition()
    }
    
    class Schedule {
        -contents: ScheduleContents
        +storage_dims()
        +compute_dims()
        +splits()
        +storage_level()
        +compute_level()
    }
    
    class Stage {
        -function: Function
        -stage_index: int
        +split()
        +fuse()
        +reorder()
        +vectorize()
        +unroll()
        +parallel()
    }
    
    class Pipeline {
        -outputs: vector~Function~
        +realize()
        +compile_to_module()
        +compile_to_file()
        +jit_compile()
    }
    
    class Generator {
        +inputs: vector~GeneratorInput~
        +outputs: vector~GeneratorOutput~
        +generate()
        +schedule()
    }
    
    Func "1" *-- "1" Function
    Function "1" *-- "1" Schedule
    Function "1" *-- "1..*" Stage
    Func --> Pipeline: used in
    Pipeline --> Buffer: produces
    Generator --> Pipeline: creates
    Generator --> Func: creates
```

Sources: [src/Func.h:699-766](src/Func.h:699-766), [src/Func.h:70-482](src/Func.h:70-482), [src/Function.h:39-94](src/Function.h:39-94), [src/Schedule.h:152-361](src/Schedule.h:152-361), [src/Pipeline.h:105-148](src/Pipeline.h:105-148), [src/Generator.h:105-148](src/Generator.h:105-148)

### Func and Function

`Func` is the primary user-facing class representing a Halide function. It wraps an internal `Function` object which holds the actual definition and implementation details.

Key capabilities of `Func`:
- Defining computations via the `operator()` overload
- Realizing (computing) results into output buffers
- Applying scheduling directives to control execution

```mermaid
flowchart TD
    A["User creates Func"] --> B["Define computation using operator()"]
    B --> C["Apply scheduling directives\n(compute_root, vectorize, etc.)"]
    C --> D{"Compile and run"}
    D --> E["realize(): Run immediately\nvia JIT compilation"]
    D --> F["compile_to_*(): Generate code\nfor ahead-of-time compilation"]
```

Sources: [src/Func.h:699-766](src/Func.h:699-766), [src/Func.cpp:65-89](src/Func.cpp:65-89), [src/Func.cpp:108-233](src/Func.cpp:108-233)

#### Definition and Updates

A `Func` can be defined in several ways:
- Pure definition: `f(x, y) = x + y`
- Update definition: `f(r.x, r.y) += 1` (using reduction domains)
- Multiple outputs (tuple): `f(x, y) = Tuple(x, y, x+y)`

The initial definition of a function must be pure (no self-references, no reduction variables). Update definitions can use reduction variables and reference the function itself.

Sources: [src/Func.cpp:108-156](src/Func.cpp:108-156), [src/Func.h:519-575](src/Func.h:519-575)

### FuncRef and Call Syntax

`FuncRef` represents a reference to a specific point in a `Func` and serves as both:
- A call to the function (when used as an expression)
- A way to define or update the function (when used on the left of an assignment)

```cpp
// Define the function
f(x, y) = x + y;  // Returns FuncRef, used for definition

// Call the function in another definition
g(x, y) = f(x, y) * 2;  // FuncRef converted to Expr
```

Sources: [src/Func.h:489-594](src/Func.h:489-594), [src/Func.cpp:249-320](src/Func.cpp:249-320)

### Scheduling and Stage

Every `Func` has an associated `Schedule` that controls how it's computed. The schedule is manipulated through methods on the `Func` or `Stage` class.

A `Stage` represents either the initial definition of a function or one of its updates. Each stage has its own schedule that can be individually controlled.

Key scheduling operations:
- Controlling loop order: `reorder`, `split`, `fuse`, `tile`
- Parallel execution: `parallel`, `vectorize`, `unroll`
- Storage and compute placement: `compute_at`, `store_at`, `compute_root`, `compute_inline`

```mermaid
flowchart TD
    subgraph Scheduling Transformations
        A["Original loops:\nfor y:\n  for x:"] --> B["split(x, xo, xi, 8):\nfor y:\n  for xo:\n    for xi:"]
        B --> C["reorder(y, xo, xi):\nfor y:\n  for xo:\n    for xi:"]
        C --> D["vectorize(xi):\nfor y:\n  for xo:\n    vectorized xi:"]
        D --> E["parallel(y):\nparallel for y:\n  for xo:\n    vectorized xi:"]
    end
```

Sources: [src/Func.h:343-476](src/Func.h:343-476), [src/Schedule.h:32-150](src/Schedule.h:32-150), [src/Schedule.cpp:56-113](src/Schedule.cpp:56-113)

### Pipeline

A `Pipeline` represents a group of functions that form a complete imaging pipeline. It's created from one or more output `Func`s and provides methods for:
- Realizing (computing) the results
- Compiling to various targets (object files, libraries, etc.)
- JIT compilation and execution

```mermaid
flowchart TD
    A["Create Pipeline\nfrom output Func(s)"] --> B{"Compilation Mode"}
    B --> C["JIT Compilation\npipeline.realize()"]
    B --> D["AOT Compilation\npipeline.compile_to_*()"]
    C --> E["Result in memory"]
    D --> F["Static library\nObject file\nASM code\nC/C++ code"]
```

Sources: [src/Pipeline.h:105-148](src/Pipeline.h:105-148), [src/Pipeline.cpp:194-207](src/Pipeline.cpp:194-207), [src/Pipeline.cpp:290-344](src/Pipeline.cpp:290-344)

### Generator

The `Generator` system provides a structured way to create reusable Halide components. It offers:
- Clear separation of algorithm definition (`generate()`) from scheduling (`schedule()`)
- Typed inputs and outputs
- Support for compile-time parameters
- Simplified AOT compilation

```mermaid
classDiagram
    class Generator {
        +GeneratorParam<T> params
        +Input<Func> input_funcs
        +Input<Buffer<T>> input_buffers
        +Input<T> input_scalars
        +Output<Func> output_funcs
        +generate()
        +schedule()
    }

    class Example_Generator {
        +GeneratorParam<int> tile_size
        +Input<Buffer<uint8_t>> input
        +Output<Func> output
        +generate()
        +schedule()
    }

    Generator <|-- Example_Generator
```

A typical Generator defines:
1. Input/output parameters and buffers
2. A `generate()` method that defines the algorithm
3. A `schedule()` method that optimizes the computation

Sources: [src/Generator.h:4-258](src/Generator.h:4-258), [src/Generator.cpp:19-31](src/Generator.cpp:19-31), [test/generator/stubtest_generator.cpp:21-89](test/generator/stubtest_generator.cpp:21-89)

## Frontend API Workflow

The typical workflow when using Halide's Frontend API follows these steps:

```mermaid
flowchart TD
    A["1. Define Variables\nVar x, y;"] --> B["2. Define Algorithm\nFunc f;\nf(x, y) = expression;"]
    B --> C["3. Apply Schedule\nf.vectorize(x, 8).parallel(y);"]
    C --> D{"4. Compile and Run"}
    D --> E["JIT: f.realize(width, height);"]
    D --> F["AOT: f.compile_to_static_library(...);"]
```

Sources: [src/Func.h:699-766](src/Func.h:699-766), [src/Pipeline.h:290-395](src/Pipeline.h:290-395)

### 1. Algorithm Definition

Start by defining the variables and functions that represent your computation:

```cpp
// Pure definition
Var x, y;
Func f;
f(x, y) = x + y;

// Update definition (reduction)
RDom r(0, 100, 0, 100);
f(r.x, r.y) += 1;

// Multi-output function
Func g;
g(x, y) = Tuple(x, y, x*y);
```

Sources: [src/Func.h:519-575](src/Func.h:519-575), [src/Func.cpp:108-156](src/Func.cpp:108-156)

### 2. Scheduling

After defining your algorithm, specify how it should be executed:

```cpp
// Execution strategy
f.vectorize(x, 8)      // Vectorize the x dimension with vector width 8
 .parallel(y)          // Parallelize across the y dimension
 .compute_root();      // Compute the entire function before its consumers

// For multi-stage functions, schedule each stage
f.update().unroll(r.x, 2);
```

Sources: [src/Func.h:343-476](src/Func.h:343-476), [src/ScheduleFunctions.cpp:172-455](src/ScheduleFunctions.cpp:172-455)

### 3. Compilation and Execution

Finally, compile and run your Halide program:

```cpp
// JIT compilation and immediate execution
Buffer<int> result = f.realize({width, height});

// Ahead-of-time (AOT) compilation
f.compile_to_static_library("my_function", {input}, "my_func");
```

Sources: [src/Pipeline.cpp:290-344](src/Pipeline.cpp:290-344), [src/Module.cpp:1-58](src/Module.cpp:1-58)

## Advanced Features

### Generator System

For more complex applications, the Generator system provides a structured way to create reusable Halide components:

```cpp
class MyGenerator : public Generator<MyGenerator> {
public:
    // Parameters that affect code generation
    GeneratorParam<int> tile_size{"tile_size", 32};
    
    // Input and output definitions
    Input<Buffer<uint8_t>> input{"input", 3};
    Output<Func> output{"output", 3};
    
    void generate() {
        // Define the algorithm
        Var x, y, c;
        output(x, y, c) = input(x, y, c) * 2;
    }
    
    void schedule() {
        // Optimize the computation
        output.vectorize(x, 8).parallel(y);
    }
};
```

Generators support:
- JIT and AOT compilation
- Multiple inputs and outputs
- Typed parameters with ranges
- Creating C++ stub files for easy integration

Sources: [src/Generator.h:10-258](src/Generator.h:10-258), [test/generator/stubtest_generator.cpp:21-89](test/generator/stubtest_generator.cpp:21-89), [test/generator/stubuser_generator.cpp:23-67](test/generator/stubuser_generator.cpp:23-67)

### Function Composition and Reuse

Halide encourages function composition and reuse:

```cpp
// Define reusable components
Func gradient(Var x, Var y) {
    Func g;
    g(x, y) = x + y;
    return g;
}

// Use in larger algorithm
Func composite() {
    Var x, y;
    Func input = gradient(x, y);
    Func output;
    output(x, y) = input(x, y) * 2;
    return output;
}
```

Sources: [test/generator/stubuser_generator.cpp:38-67](test/generator/stubuser_generator.cpp:38-67), [test/generator/stubtest_jittest.cpp:26-97](test/generator/stubtest_jittest.cpp:26-97)

## Frontend API Best Practices

1. **Separate algorithm from schedule**: Define your algorithm clearly first, then focus on optimization.

2. **Composition over complexity**: Build complex pipelines by composing simple functions.

3. **Use Generators for reusable components**: The Generator system makes it easier to create and maintain reusable Halide components.

4. **Test with JIT, deploy with AOT**: Use JIT compilation for rapid development and testing, but AOT compilation for deployment.

5. **Profile-guided optimization**: Use Halide's tracing and profiling capabilities to identify and optimize bottlenecks.

Sources: [src/Func.h:4-7](src/Func.h:4-7), [src/Generator.h:4-58](src/Generator.h:4-58), [src/Pipeline.h:4-9](src/Pipeline.h:4-9)

---

# Page: Func and Pipeline

# Func and Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AllocationBoundsInference.cpp](src/AllocationBoundsInference.cpp)
- [src/Bounds.cpp](src/Bounds.cpp)
- [src/Bounds.h](src/Bounds.h)
- [src/BoundsInference.cpp](src/BoundsInference.cpp)
- [src/Func.cpp](src/Func.cpp)
- [src/Func.h](src/Func.h)
- [src/Function.cpp](src/Function.cpp)
- [src/Function.h](src/Function.h)
- [src/Pipeline.cpp](src/Pipeline.cpp)
- [src/Pipeline.h](src/Pipeline.h)
- [src/Schedule.cpp](src/Schedule.cpp)
- [src/Schedule.h](src/Schedule.h)
- [src/ScheduleFunctions.cpp](src/ScheduleFunctions.cpp)
- [src/StorageFlattening.cpp](src/StorageFlattening.cpp)
- [src/WrapCalls.cpp](src/WrapCalls.cpp)
- [src/WrapCalls.h](src/WrapCalls.h)
- [test/correctness/bounds_query_respects_specialize_fail.cpp](test/correctness/bounds_query_respects_specialize_fail.cpp)

</details>



## Purpose and Scope

This page describes the core user-facing abstractions in Halide: `Func` and `Pipeline`. These classes provide the front-end API for defining image processing computations and executing them. A `Func` represents a single function with its definition and scheduling directives, while a `Pipeline` represents one or more output `Func`s that can be compiled and executed together.

For information about scheduling directives applied to `Func`s, see [Scheduling System](#3.2). For compile-time parameterized pipelines using the Generator framework, see [Generator Framework](#3.3). For buffer management and memory handling, see [Buffer Management API](#3.4).

---

## Overview

```mermaid
graph TB
    subgraph "User Code"
        USER["User defines<br/>Func computations"]
    end
    
    subgraph "Frontend API (Func.h/cpp, Pipeline.h/cpp)"
        FUNC["Func<br/>User-facing handle<br/>Wraps Function"]
        FUNCREF["FuncRef<br/>f(x,y) syntax<br/>LHS/RHS of definitions"]
        STAGE["Stage<br/>Schedule handle<br/>for one definition"]
        PIPELINE["Pipeline<br/>Collection of output Funcs<br/>Execution unit"]
    end
    
    subgraph "Internal Representation (Function.h/cpp)"
        FUNCTION["Function<br/>FunctionContents*<br/>Name, args, definitions"]
        DEFINITION["Definition<br/>Pure or update def<br/>Args, values, schedule"]
        FUNCSCHEDULE["FuncSchedule<br/>Storage, compute_at<br/>Cross-stage directives"]
        STAGESCHEDULE["StageSchedule<br/>Dims, splits, loops<br/>Per-definition schedule"]
    end
    
    subgraph "Compilation"
        LOWER["lower() in Lower.cpp<br/>50+ IR passes"]
        MODULE["Module<br/>LoweredFunc + metadata"]
    end
    
    USER --> FUNC
    FUNC --> FUNCREF
    FUNC --> STAGE
    FUNC -.wraps.-> FUNCTION
    FUNCREF -.creates/updates.-> DEFINITION
    STAGE -.modifies.-> STAGESCHEDULE
    
    FUNCTION --> DEFINITION
    FUNCTION --> FUNCSCHEDULE
    DEFINITION --> STAGESCHEDULE
    
    PIPELINE -.contains.-> FUNCTION
    PIPELINE --> LOWER
    LOWER --> MODULE
    
    style FUNC fill:#e1f5ff
    style PIPELINE fill:#e1f5ff
    style FUNCTION fill:#ffe1e1
    style LOWER fill:#e1ffe1
```

**Diagram: Func and Pipeline Architecture**

The `Func` class provides syntactic sugar for defining computations. Internally, each `Func` wraps a `Function` object that stores the actual definition. A `Pipeline` collects one or more output `Func`s and orchestrates their compilation and execution.

Sources: [src/Func.h:1-700](), [src/Pipeline.h:1-350](), [src/Function.h:1-250]()

---

## Func - The Computation Abstraction

### Class Structure and Key Members

```mermaid
classDiagram
    class Func {
        -Function func
        +Func()
        +Func(string name)
        +Func(Expr e)
        +operator()(vector~Var~) FuncRef
        +operator()(vector~Expr~) FuncRef
        +name() string
        +args() vector~Var~
        +value() Expr
        +values() Tuple
        +defined() bool
        +has_update_definition() bool
        +num_update_definitions() int
        +dimensions() int
        +outputs() int
        +trace_loads()
        +trace_stores()
        +trace_realizations()
    }
    
    class FuncRef {
        -Function func
        -vector~Expr~ args
        -int implicit_placeholder_pos
        -int implicit_count
        +operator=(Expr) Stage
        +operator=(Tuple) Stage
        +operator+=(Expr) Stage
        +operator-=(Expr) Stage
        +operator*=(Expr) Stage
        +operator/=(Expr) Stage
        +operator Expr()
        +operator[](int) FuncTupleElementRef
    }
    
    class Stage {
        -Function function
        -Definition definition
        -size_t stage_index
        +split()
        +fuse()
        +parallel()
        +vectorize()
        +unroll()
        +compute_at()
        +store_at()
        +compute_root()
        +compute_inline()
        +rfactor() Func
        +name() string
    }
    
    class Function {
        -FunctionPtr contents
        +name() string
        +args() vector~string~
        +values() vector~Expr~
        +define()
        +define_update()
        +definition() Definition
        +update(int idx) Definition
        +schedule() FuncSchedule
        +has_pure_definition() bool
        +has_update_definition() bool
        +has_extern_definition() bool
    }
    
    Func --> Function : wraps
    Func --> FuncRef : operator() returns
    FuncRef --> Stage : assignment creates
    Stage --> Function : modifies schedule
```

**Diagram: Func Class Hierarchy**

Sources: [src/Func.h:60-700](), [src/Func.cpp:65-90]()

### Pure Definitions

A `Func` begins with a **pure definition** that specifies how to compute its value at each coordinate. The syntax uses `operator()` to create a `FuncRef`, which can then be assigned an `Expr` or `Tuple`:

```cpp
// From user code - not in codebase
Func f;
Var x, y;
f(x, y) = x + y;  // Pure definition
```

When you write `f(x, y) = expr`, several things happen:

1. `f.operator()(x, y)` is called, returning a `FuncRef` [src/Func.cpp:251-254]()
2. The implicit placeholder `_` is expanded if present [src/Func.cpp:261-289]()
3. `FuncRef::operator=(expr)` is called, which creates the definition [src/Func.cpp:1228-1274]()
4. The definition is stored in the internal `Function` object

The pure definition establishes:
- The **arguments** (left-hand side): `f(x, y)` means `f` takes two arguments
- The **values** (right-hand side): the expression to compute
- The **dimensionality**: determined by the number of arguments

Sources: [src/Func.cpp:251-322](), [src/Func.cpp:1228-1274]()

### Update Definitions (Reductions)

A `Func` can have **update definitions** that modify previously computed values, typically used for reductions. Update definitions are created when:

1. A `Func` with an existing pure definition is assigned to again with a `RDom`
2. Using accumulation operators like `+=`, `-=`, `*=`, `/=`

```cpp
// Example from documentation (not actual code)
f(x) = 0;              // Pure definition
RDom r(0, 100);
f(x) += g(x, r);       // Update definition
```

Update definitions are stored separately from the pure definition in a vector [src/Function.h:96-97]():

| Property | Pure Definition | Update Definition |
|----------|----------------|-------------------|
| Index | 0 | 1, 2, 3, ... |
| LHS | Pure vars only | Pure vars + RVars |
| RHS | Pure expression | Can use self-reference |
| Reduction domain | None | Optional RDom |

Each update definition creates a new `Stage` with its own scheduling directives. Access them via:
- `func.update(idx)` returns the `idx`-th update definition
- `func.update_args(idx)` returns the LHS arguments [src/Func.cpp:127-135]()
- `func.update_values(idx)` returns the RHS values [src/Func.cpp:151-158]()
- `func.rvars(idx)` returns the reduction variables [src/Func.cpp:164-176]()

Sources: [src/Func.cpp:127-190](), [src/Func.cpp:1345-1422]()

### FuncRef and Assignment Operators

The `FuncRef` class represents an unevaluated reference to a function at specific coordinates: `f(x, y)`. It can act as either:

1. **LHS of a definition** - creates or updates the function definition
2. **RHS of an expression** - calls the function (implicit `operator Expr()`)

```mermaid
stateDiagram-v2
    [*] --> FuncRef: f.operator()(args)
    FuncRef --> CreateDefinition: operator=(Expr/Tuple)
    FuncRef --> UpdateDefinition: operator+=(Expr), etc
    FuncRef --> CallFunction: implicit conversion to Expr
    CreateDefinition --> Stage
    UpdateDefinition --> Stage
    CallFunction --> Call_Node
```

**Diagram: FuncRef Lifecycle**

The assignment operators [src/Func.cpp:1345-1422]() handle different accumulation patterns:

| Operator | Behavior | Initial Value if Undefined |
|----------|----------|---------------------------|
| `operator=` | Direct assignment | N/A - defines the function |
| `operator+=` | Addition | 0 |
| `operator-=` | Subtraction | 0 |
| `operator*=` | Multiplication | 1 |
| `operator/=` | Division | 1 |

Sources: [src/Func.h:495-619](), [src/Func.cpp:1228-1422]()

### Arguments and Outputs

A `Func` has:

**Arguments** (inputs): The pure variables on the LHS of the definition
- Retrieved via `func.args()` [src/Func.cpp:97-105]()
- Returned as `vector<Var>`
- Determines the dimensionality of the function

**Values** (outputs): The expressions on the RHS
- Retrieved via `func.value()` for single outputs [src/Func.cpp:110-116]()
- Retrieved via `func.values()` for tuples [src/Func.cpp:119-123]()
- A `Func` can produce a tuple of values

**Dimensionality and Type**:
- `func.dimensions()` returns the number of arguments [src/Func.cpp:243-249]()
- `func.outputs()` returns the number of output values [src/Func.cpp:229-235]()
- `func.types()` returns the output types [src/Func.cpp:220-226]()

Sources: [src/Func.cpp:97-249]()

---

## Internal Representation: Function

While `Func` is the user-facing API, the internal representation is `Function`, which wraps a `FunctionContents` via `FunctionPtr`.

```mermaid
graph LR
    subgraph "User Space"
        FUNC1["Func f"]
        FUNC2["Func g"]
    end
    
    subgraph "Internal Space"
        FPTR1["FunctionPtr<br/>Reference-counted"]
        FPTR2["FunctionPtr<br/>Reference-counted"]
        FGROUP["FunctionGroup<br/>members vector"]
        FCONTENTS1["FunctionContents<br/>name, args, output_types<br/>init_def, updates<br/>func_schedule"]
        FCONTENTS2["FunctionContents<br/>..."]
    end
    
    FUNC1 --> FPTR1
    FUNC2 --> FPTR2
    FPTR1 --> FGROUP
    FPTR2 --> FGROUP
    FGROUP --> FCONTENTS1
    FGROUP --> FCONTENTS2
```

**Diagram: Func to Function Mapping**

Key differences:

| Aspect | Func | Function |
|--------|------|----------|
| Purpose | User API, syntactic sugar | Internal representation |
| Location | `src/Func.h/cpp` | `src/Function.h/cpp` |
| Members | `Function func` | `FunctionPtr contents` |
| Definition | Via `operator=` | Via `define()`, `define_update()` |
| Access | Public API | Internal API |

The `FunctionContents` structure [src/Function.cpp:65-177]() contains:
- `name` and `origin_name`
- `output_types` and `required_types`
- `args` - the pure variable names
- `func_schedule` - cross-stage scheduling (storage_dims, compute_at, wrappers)
- `init_def` - the pure `Definition`
- `updates` - vector of update `Definition`s
- `extern_arguments` - for extern functions
- Tracing and profiling flags

Sources: [src/Function.h:39-200](), [src/Function.cpp:65-177]()

---

## Pipeline - The Execution Unit

### Pipeline Construction

A `Pipeline` is constructed from one or more output `Func`s:

```cpp
// From Pipeline.h/cpp - actual constructors
Pipeline p1(output_func);                    // Single output
Pipeline p2({func1, func2, func3});          // Multiple outputs
Pipeline p3({funcs}, {requirements});        // With requirements
```

Constructor implementations [src/Pipeline.cpp:195-216]():
- `Pipeline::Pipeline(const Func &output)` - single output
- `Pipeline::Pipeline(const vector<Func> &outputs)` - multiple outputs
- `Pipeline::Pipeline(const vector<Func> &, const vector<Stmt> &)` - with requirements

The pipeline automatically:
1. Freezes the output functions [src/Pipeline.cpp:197-206]() to prevent further modification
2. Stores them in `contents->outputs` vector
3. Computes the transitive closure of all called functions

Sources: [src/Pipeline.cpp:187-217]()

### Pipeline Structure

```mermaid
graph TB
    subgraph "PipelineContents"
        OUTPUTS["outputs<br/>vector~Function~<br/>The output Funcs"]
        INFERRED["inferred_args<br/>vector~InferredArgument~<br/>Computed during lowering"]
        MODULE["module<br/>Cached lowered IR"]
        JIT_CACHE["jit_cache<br/>JITCache<br/>Compiled JIT code"]
        JIT_HANDLERS["jit_handlers<br/>JITHandlers<br/>Custom overrides"]
        JIT_EXTERNS["jit_externs<br/>map~string,JITExtern~"]
        CUSTOM_PASSES["custom_lowering_passes<br/>vector~CustomLoweringPass~"]
        REQUIREMENTS["requirements<br/>vector~Stmt~"]
    end
    
    OUTPUTS --> MODULE
    INFERRED --> MODULE
    MODULE --> JIT_CACHE
```

**Diagram: PipelineContents Structure**

Sources: [src/Pipeline.cpp:110-173]()

### Outputs and Requirements

**Outputs**: Retrieve via `pipeline.outputs()` [src/Pipeline.cpp:218-224]()
- Returns `vector<Func>` containing the output functions
- These are the functions whose values will be computed during realization

**Requirements**: Retrieve via `pipeline.requirements()` [src/Pipeline.cpp:226-228]()
- Returns `vector<Stmt>` containing additional constraints
- Used for serialization/deserialization

Sources: [src/Pipeline.cpp:218-228]()

### Compilation Paths

The `Pipeline` class provides two main execution paths:

```mermaid
graph TD
    PIPELINE["Pipeline"]
    
    subgraph "JIT Path"
        REALIZE["realize()<br/>Buffer/Realization args"]
        COMPILE_JIT["compile_jit()<br/>Internal method"]
        LOWER_JIT["lower() with JIT target"]
        JITMODULE["JITModule"]
        EXECUTE["Execute via function pointer"]
    end
    
    subgraph "AOT Path"
        COMPILE_TO["compile_to_*()<br/>Various output formats"]
        COMPILE_MODULE["compile_to_module()"]
        LOWER_AOT["lower() with AOT target"]
        MODULE["Module"]
        OUTPUT["Object/Library/Header/etc"]
    end
    
    PIPELINE --> REALIZE
    PIPELINE --> COMPILE_TO
    
    REALIZE --> COMPILE_JIT
    COMPILE_JIT --> LOWER_JIT
    LOWER_JIT --> JITMODULE
    JITMODULE --> EXECUTE
    
    COMPILE_TO --> COMPILE_MODULE
    COMPILE_MODULE --> LOWER_AOT
    LOWER_AOT --> MODULE
    MODULE --> OUTPUT
```

**Diagram: Pipeline Compilation Paths**

**JIT Compilation** [src/Pipeline.cpp:686-878]():
- `pipeline.realize(...)` triggers JIT compilation if not cached
- Compiles to in-memory function pointers
- Uses LLVM ORC JIT infrastructure
- Caches compiled code for reuse

**AOT Compilation** [src/Pipeline.cpp:290-407]():
- `compile_to_bitcode()` - LLVM bitcode (.bc)
- `compile_to_llvm_assembly()` - LLVM IR (.ll)
- `compile_to_object()` - Object file (.o/.obj)
- `compile_to_header()` - C header (.h)
- `compile_to_assembly()` - Assembly (.s/.asm)
- `compile_to_c()` - C++ source (.cpp)
- `compile_to_static_library()` - Static library (.a/.lib)
- `compile_to_file()` - Object + header

All paths go through `lower()` [src/Lower.h]() which applies 50+ IR transformation passes.

Sources: [src/Pipeline.cpp:290-407](), [src/Pipeline.cpp:686-878]()

---

## Execution Flow: Func to Executable Code

```mermaid
flowchart TD
    A["User defines Func computations"] --> B["Func wraps Function"]
    B --> C["User calls pipeline.realize()<br/>or pipeline.compile_to_*()"]
    
    C --> D{"Cached?"}
    D -->|Yes| E["Use cached JITModule or Module"]
    D -->|No| F["infer_arguments()"]
    
    F --> G["lower()<br/>50+ IR passes"]
    G --> H["Produces Module with LoweredFunc"]
    
    H --> I{"JIT or AOT?"}
    
    I -->|JIT| J["compile_jit_cache()"]
    J --> K["CodeGen_LLVM generates LLVM IR"]
    K --> L["LLVM ORC JIT compiles to machine code"]
    L --> M["JITModule with function pointer"]
    M --> N["Call via function pointer"]
    
    I -->|AOT| O["Module::compile()"]
    O --> P["CodeGen backend generates code"]
    P --> Q["LLVM outputs object/bitcode/asm"]
    Q --> R["Static library or object files"]
    R --> S["Link with application"]
    
    E --> N
```

**Diagram: Execution Flow from Func to Compiled Code**

### Step-by-Step Flow

**1. Definition Phase** [src/Func.cpp:1228-1274]()
   - User creates `Func` objects
   - Defines computations via `operator=` on `FuncRef`
   - Each `Func` wraps a `Function` with `Definition`(s)

**2. Pipeline Construction** [src/Pipeline.cpp:195-216]()
   - User creates `Pipeline` from output `Func`(s)
   - Functions are frozen to prevent modification
   - Transitive closure of dependencies computed

**3. Argument Inference** [src/Pipeline.cpp:409-444]()
   - `infer_arguments()` analyzes the IR
   - Determines input buffers, scalars, and parameters
   - Adds user context argument if not present

**4. Lowering** [src/Lower.h/cpp]()
   - Builds loop nests via `ScheduleFunctions` [src/ScheduleFunctions.cpp]()
   - Infers bounds via `BoundsInference` [src/BoundsInference.cpp]()
   - Allocates storage via `StorageFlattening` [src/StorageFlattening.cpp]()
   - 50+ other IR transformation passes
   - Produces `Module` with `LoweredFunc`

**5a. JIT Execution** [src/Pipeline.cpp:686-878]()
   - `compile_jit_cache()` generates LLVM IR via `CodeGen_LLVM`
   - LLVM ORC JIT compiles to machine code
   - Returns `JITModule` with function pointers
   - `realize()` calls the function pointer with buffers

**5b. AOT Compilation** [src/Pipeline.cpp:290-407]()
   - `Module::compile()` generates code via backend
   - LLVM outputs object files, bitcode, assembly, etc.
   - User links with application

Sources: [src/Pipeline.cpp:290-878](), [src/Lower.h:1-100]()

---

## Key Data Structures Summary

| Class | File | Purpose | Key Members |
|-------|------|---------|-------------|
| `Func` | `src/Func.h` | User-facing function handle | `Function func`, `operator()`, `value()`, scheduling methods |
| `FuncRef` | `src/Func.h` | Unevaluated function reference | `operator=`, `operator+=`, conversion to `Expr` |
| `Stage` | `src/Func.h` | Scheduling handle for one definition | `split()`, `parallel()`, `compute_at()`, etc. |
| `Pipeline` | `src/Pipeline.h` | Collection of outputs for execution | `outputs`, `realize()`, `compile_to_*()` |
| `Function` | `src/Function.h` | Internal representation | `name`, `args`, `definition()`, `updates` |
| `FunctionContents` | `src/Function.cpp` | Actual function data | All function metadata and definitions |
| `Definition` | `src/Definition.h` | Single function definition | `args()`, `values()`, `schedule()` |

Sources: [src/Func.h:1-700](), [src/Pipeline.h:1-350](), [src/Function.h:1-250]()

---

# Page: Scheduling System

# Scheduling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AllocationBoundsInference.cpp](src/AllocationBoundsInference.cpp)
- [src/Bounds.cpp](src/Bounds.cpp)
- [src/Bounds.h](src/Bounds.h)
- [src/BoundsInference.cpp](src/BoundsInference.cpp)
- [src/Func.cpp](src/Func.cpp)
- [src/Func.h](src/Func.h)
- [src/Function.cpp](src/Function.cpp)
- [src/Function.h](src/Function.h)
- [src/Pipeline.cpp](src/Pipeline.cpp)
- [src/Pipeline.h](src/Pipeline.h)
- [src/Schedule.cpp](src/Schedule.cpp)
- [src/Schedule.h](src/Schedule.h)
- [src/ScheduleFunctions.cpp](src/ScheduleFunctions.cpp)
- [src/StorageFlattening.cpp](src/StorageFlattening.cpp)
- [src/WrapCalls.cpp](src/WrapCalls.cpp)
- [src/WrapCalls.h](src/WrapCalls.h)
- [test/correctness/bounds_query_respects_specialize_fail.cpp](test/correctness/bounds_query_respects_specialize_fail.cpp)

</details>



The scheduling system in Halide separates algorithm definition from execution strategy. Users specify scheduling directives via the `Func` and `Stage` API, which are stored in `FuncSchedule` and `StageSchedule` structures. During lowering, the `ScheduleFunctions` pass transforms these directives into concrete loop nests.

For information about `Func` definitions that scheduling is applied to, see page 3.1. For details on how schedules are lowered to IR, see page 4.3.

## Scheduling Architecture

Scheduling directives control:

1. **Compute placement** - Where and when values are computed (`compute_at`, `compute_root`, `store_at`)
2. **Loop structure** - How loops are organized (`split`, `fuse`, `reorder`, `tile`)
3. **Parallel execution** - How iterations are parallelized (`parallel`, `vectorize`, `unroll`, `gpu_blocks`, `gpu_threads`)
4. **Memory management** - Storage layout and lifetime (`store_at`, `compute_inline`, `fold_storage`)

### Scheduling in Natural Language Space to Code Entity Space

```mermaid
flowchart TB
    subgraph NLS["Natural Language Space"]
        Algorithm["Algorithm Definition"]
        Directives["Scheduling Directives"]
    end
    
    subgraph CES["Code Entity Space"]
        Func["Func API\n(Func.h)"]
        Stage["Stage API\n(Func.h:70-490)"]
        FuncSchedule["FuncSchedule\n(Schedule.h:203-302)"]
        StageSchedule["StageSchedule\n(Schedule.h:320-441)"]
        ScheduleFunctions["build_loop_nest\n(ScheduleFunctions.cpp:184-467)"]
        IR["Loop Nest IR"]
    end
    
    Algorithm --> Func
    Directives --> Stage
    Func --> FuncSchedule
    Stage --> StageSchedule
    FuncSchedule --> ScheduleFunctions
    StageSchedule --> ScheduleFunctions
    ScheduleFunctions --> IR
```

Sources: [src/Func.h:70-490](), [src/Schedule.h:203-441](), [src/ScheduleFunctions.cpp:184-467]()

## Key Data Structures

The scheduling system consists of several interconnected data structures:

### Core Scheduling Classes

```mermaid
classDiagram
    class Func {
        Function func
        +compute_root() Func
        +compute_at(LoopLevel) Func
        +store_at(LoopLevel) Func
        +compute_inline() Func
        +update(int) Stage
        +vectorize(Var, Expr) Func
        +parallel(Var) Func
    }
    
    class Stage {
        Function function
        Definition definition
        size_t stage_index
        vector~Var~ dim_vars
        +split(VarOrRVar, VarOrRVar, VarOrRVar, Expr, TailStrategy) Stage
        +fuse(VarOrRVar, VarOrRVar, VarOrRVar) Stage
        +reorder(vector~VarOrRVar~) Stage
        +vectorize(VarOrRVar, Expr, TailStrategy) Stage
        +parallel(VarOrRVar) Stage
        +unroll(VarOrRVar, Expr, TailStrategy) Stage
        +gpu_blocks(VarOrRVar) Stage
        +gpu_threads(VarOrRVar) Stage
        +compute_with(Stage, VarOrRVar) Stage
        +rfactor(vector~pair~RVar,Var~~) Func
        +atomic(bool) Stage
        +allow_race_conditions() Stage
    }
    
    class Function {
        FunctionPtr contents
        FuncSchedule func_schedule
        Definition init_def
        vector~Definition~ updates
    }
    
    class FuncSchedule {
        LoopLevel store_level
        LoopLevel compute_level
        vector~Bound~ bounds
        vector~StorageDim~ storage_dims
        map~string,LoopLevel~ wrappers
        bool memoized
    }
    
    class StageSchedule {
        vector~Dim~ dims
        vector~Split~ splits
        vector~ReductionVariable~ rvars
        vector~PrefetchDirective~ prefetches
        bool allow_race_conditions
        bool atomic
        bool override_atomic_associativity_test
    }
    
    class Dim {
        string var
        ForType for_type
        DeviceAPI device_api
        DimType dim_type
        Partition partition_policy
    }
    
    class Split {
        string old_var
        string outer
        string inner
        Expr factor
        bool exact
        TailStrategy tail
        SplitType split_type
    }
    
    Func --> Function
    Stage --> Function
    Stage --> Definition
    Function --> FuncSchedule
    Definition --> StageSchedule
    StageSchedule --> Dim
    StageSchedule --> Split
```

Sources: [src/Func.h:70-490](), [src/Function.h:39-282](), [src/Schedule.h:203-441]()

### LoopLevel

`LoopLevel` (defined in [src/Schedule.h:152-302]()) specifies where computation should occur in a loop nest. It is implemented as a reference-counted pointer to `LoopLevelContents` [src/Schedule.cpp:20-53]().

**LoopLevel Construction and Usage**

```mermaid
flowchart TB
    subgraph "LoopLevel Construction"
        Root["LoopLevel::root()"]
        Inlined["LoopLevel::inlined()"]
        FuncVar["LoopLevel(func, var)"]
    end
    
    subgraph "Internal Representation"
        LLC["LoopLevelContents\n- func_name: string\n- var_name: string\n- stage_index: int\n- is_rvar: bool\n- locked: bool"]
    end
    
    subgraph "Usage in FuncSchedule"
        ComputeLevel["compute_level"]
        StoreLevel["store_level"]
    end
    
    Root --> LLC
    Inlined --> LLC
    FuncVar --> LLC
    LLC --> ComputeLevel
    LLC --> StoreLevel
```

LoopLevels have two states:
- **Unlocked**: Can be mutated via `set()` but not inspected. Used during user code construction.
- **Locked**: Can be inspected (via `func()`, `var()`, etc.) but not mutated. Locked during lowering [src/Schedule.cpp:80-122]().

Sources: [src/Schedule.h:152-302](), [src/Schedule.cpp:20-122]()

### Stage

A `Stage` represents a single definition (pure or update) of a `Func`. The `Stage` class [src/Func.h:70-490]() provides methods to schedule that specific definition. Each `Func` has one pure definition (stage 0) and zero or more update definitions (stages 1, 2, ...).

**Stage Indexing and Access**

```mermaid
flowchart TB
    F["Func f"]
    Init["f(x, y) = init_expr\nStage 0: init_def"]
    U0["f(x, y) += update_expr_0\nStage 1: updates[0]"]
    U1["f(x, y) *= update_expr_1\nStage 2: updates[1]"]
    
    F --> Init
    F --> U0
    F --> U1
    
    Init --> |"f or f.update(0)"| S0["Stage(function, init_def, 0)"]
    U0 --> |"f.update(1)"| S1["Stage(function, updates[0], 1)"]
    U1 --> |"f.update(2)"| S2["Stage(function, updates[1], 2)"]
    
    S0 --> Sched0["StageSchedule in init_def"]
    S1 --> Sched1["StageSchedule in updates[0]"]
    S2 --> Sched2["StageSchedule in updates[1]"]
```

Sources: [src/Func.h:70-490](), [src/Func.cpp:96-105]()

## Loop Transformation Directives

Loop transformations modify the `splits` vector in `StageSchedule` [src/Schedule.h:343-356](). During lowering, `apply_split` [src/ApplySplit.h]() applies these transformations to generate loop bounds and predicates.

### Split Operation

The `split` directive divides a loop dimension into outer and inner loops [src/Func.cpp:1068-1125]().

**Split Implementation Flow**

```mermaid
flowchart TB
    UserCall["stage.split(x, xo, xi, factor, tail)"]
    SplitStruct["Split object created:\n- old_var: x\n- outer: xo\n- inner: xi\n- factor: factor\n- tail: TailStrategy"]
    PushSplit["Pushed to StageSchedule.splits"]
    Lowering["During Lowering:\nbuild_loop_nest()"]
    ApplySplit["apply_split()\nScheduleFunctions.cpp:229-264"]
    LetStmts["Generate let statements:\nxo.loop_min, xo.loop_max\nxi.loop_min, xi.loop_max"]
    Predicates["Optional predicates\nfor tail handling"]
    
    UserCall --> SplitStruct
    SplitStruct --> PushSplit
    PushSplit --> Lowering
    Lowering --> ApplySplit
    ApplySplit --> LetStmts
    ApplySplit --> Predicates
```

**Split Types**

| Split Type | Description | Example |
|------------|-------------|---------|
| `SplitVar` | Standard split | `split(x, xo, xi, 4)` creates `for xo: for xi: ...` |
| `RenameVar` | Rename without splitting | `rename(x, x_renamed)` |
| `FuseVars` | Fuse two variables | `fuse(x, y, fxy)` creates single loop |
| `PurifyRVar` | Convert RVar to Var | Used internally for rfactor |

Sources: [src/Func.cpp:1068-1125](), [src/Schedule.h:343-356](), [src/ApplySplit.h]()

### Fuse Operation

The `fuse` directive combines two loop dimensions [src/Func.cpp:1127-1158]().

```mermaid
flowchart LR
    Before["for outer:\n  for inner:"]
    Fuse["fuse(outer, inner, fused)"]
    After["for fused:\n  // fused = outer * inner_extent + inner"]
    
    Before --> Fuse
    Fuse --> After
```

Sources: [src/Func.cpp:1127-1158](), [src/ApplySplit.h]()

### Reorder Operation

The `reorder` directive changes the nesting order of loops by rearranging the `dims` vector [src/Func.cpp:1185-1239]().

```mermaid
flowchart LR
    Before["dims = [x, y, z]"]
    Reorder["reorder(z, x, y)"]
    After["dims = [z, x, y]"]
    LoopNest["for z:\n  for x:\n    for y:"]
    
    Before --> Reorder
    Reorder --> After
    After --> LoopNest
```

Sources: [src/Func.cpp:1185-1239]()

### Tile Operation

The `tile` directive is a convenience method that performs multiple splits and a reorder [src/Func.cpp:1279-1354]().

```mermaid
flowchart TB
    Tile["tile(x, y, xo, yo, xi, yi, xfactor, yfactor)"]
    Split1["split(x, xo, xi, xfactor)"]
    Split2["split(y, yo, yi, yfactor)"]
    Reorder["reorder(xi, yi, xo, yo)"]
    Result["for xo:\n  for yo:\n    for xi:\n      for yi:"]
    
    Tile --> Split1
    Tile --> Split2
    Split1 --> Reorder
    Split2 --> Reorder
    Reorder --> Result
```

Sources: [src/Func.cpp:1279-1354]()

## Parallel Execution Directives

These directives set the `for_type` field of `Dim` objects [src/Schedule.h:307-319]().

### ForType Enumeration

The `ForType` enum [src/IROperator.h]() specifies how loop iterations are executed:

| ForType | Description | Applied By |
|---------|-------------|------------|
| `Serial` | Sequential execution | Default |
| `Parallel` | Thread-level parallelism | `parallel()` [src/Func.cpp:1356-1369]() |
| `Vectorized` | SIMD vectorization | `vectorize()` [src/Func.cpp:1371-1405]() |
| `Unrolled` | Loop unrolling | `unroll()` [src/Func.cpp:1407-1440]() |
| `GPUBlock` | GPU block dimension | `gpu_blocks()` [src/Func.cpp:1622-1676]() |
| `GPUThread` | GPU thread dimension | `gpu_threads()` [src/Func.cpp:1542-1596]() |
| `GPULane` | GPU lane/warp | `gpu_lanes()` [src/Func.cpp:1598-1620]() |

**Setting ForType**

```mermaid
flowchart TB
    UserCall["stage.parallel(x)\nstage.vectorize(x)\netc."]
    SetDimType["set_dim_type(var, for_type)\nFunc.cpp:482-548"]
    FindDim["Find Dim in\nStageSchedule.dims"]
    SetType["dim.for_type = for_type"]
    Validate["Validation:\n- Check race conditions\n- Check split compatibility"]
    
    UserCall --> SetDimType
    SetDimType --> FindDim
    FindDim --> SetType
    SetType --> Validate
```

Sources: [src/Func.cpp:482-548](), [src/Func.cpp:1356-1676](), [src/Schedule.h:307-319]()

### Vectorize with Tail Strategy

The `vectorize` directive can include a factor and tail strategy [src/Func.cpp:1371-1405]().

```mermaid
flowchart TB
    V1["vectorize(x)"]
    V2["vectorize(x, factor)"]
    V3["vectorize(x, factor, tail)"]
    
    V1 --> |"factor from natural_vector_size"| Split
    V2 --> Split["split(x, xo, xi, factor, tail)"]
    V3 --> Split
    Split --> SetVec["set xi to Vectorized"]
```

Sources: [src/Func.cpp:1371-1405]()

### GPU Scheduling

GPU directives set both `for_type` and `device_api` [src/Func.cpp:1542-1762]().

**GPU Scheduling Hierarchy**

```mermaid
flowchart TB
    GPU["gpu(bx, by, bz, tx, ty, tz)"]
    Split1["split into block/thread pairs"]
    SetBlocks["gpu_blocks(bx, by, bz)"]
    SetThreads["gpu_threads(tx, ty, tz)"]
    
    GPU --> Split1
    Split1 --> SetBlocks
    Split1 --> SetThreads
    
    SetBlocks --> |"for_type = GPUBlock"| BDims["Dim objects for bx, by, bz"]
    SetThreads --> |"for_type = GPUThread"| TDims["Dim objects for tx, ty, tz"]
    
    BDims --> |"device_api set"| DevAPI["DeviceAPI::Default_GPU"]
    TDims --> |"device_api set"| DevAPI
```

Sources: [src/Func.cpp:1542-1762]()

## Compute and Storage Placement

These directives set `compute_level` and `store_level` in `FuncSchedule` [src/Schedule.h:203-302]().

### compute_at and store_at

**Placement Directives**

```mermaid
flowchart TB
    subgraph "FuncSchedule Fields"
        CL["compute_level: LoopLevel"]
        SL["store_level: LoopLevel"]
    end
    
    subgraph "User API"
        CR["compute_root()"]
        CA["compute_at(LoopLevel)"]
        CI["compute_inline()"]
        SR["store_root()"]
        SA["store_at(LoopLevel)"]
    end
    
    CR --> |"LoopLevel::root()"| CL
    CA --> |"LoopLevel(func, var)"| CL
    CI --> |"LoopLevel::inlined()"| CL
    SR --> |"LoopLevel::root()"| SL
    SA --> |"LoopLevel(func, var)"| SL
```

| Method | Effect | Implementation |
|--------|--------|----------------|
| `compute_root()` | Compute before all consumers | Sets `compute_level` to `LoopLevel::root()` [src/Func.cpp:1764-1773]() |
| `compute_at(f, var)` | Compute inside f's loop at var | Sets `compute_level` to `LoopLevel(f, var)` [src/Func.cpp:1775-1806]() |
| `compute_inline()` | Inline into consumers | Sets `compute_level` to `LoopLevel::inlined()` [src/Func.cpp:1808-1828]() |
| `store_at(f, var)` | Allocate inside f's loop | Sets `store_level` to `LoopLevel(f, var)` [src/Func.cpp:1830-1868]() |

Sources: [src/Func.cpp:1764-1868](), [src/Schedule.h:203-302]()

### compute_with (Fusion)

The `compute_with` directive fuses two stages to execute in the same loop nest [src/Func.cpp:1870-2067]().

**Fusion Process**

```mermaid
flowchart TB
    User["stage1.compute_with(stage2, var, align)"]
    Validate["Validation:\n- Compatible schedules\n- No circular dependencies\n- Matching loop structure"]
    Record["Record FusedPair:\n- func_1, stage_1\n- func_2, stage_2\n- var_name\n- align_strategy"]
    Lowering["During lowering:\nbuild_fused_groups()"]
    FusedLoop["Generate fused loop:\nfor var:\n  compute stage1\n  compute stage2"]
    
    User --> Validate
    Validate --> Record
    Record --> Lowering
    Lowering --> FusedLoop
```

Sources: [src/Func.cpp:1870-2067](), [src/Schedule.h:464-516]()

## TailStrategy for Handling Split Remainders

When a split factor doesn't evenly divide the loop extent, `TailStrategy` [src/Schedule.h:33-133]() determines how to handle remainder iterations.

### TailStrategy Options

| Strategy | Description | Legality | Applied in |
|----------|-------------|----------|------------|
| `RoundUp` | Round extent up to multiple of factor | Pure vars only | `apply_split()` extends bounds |
| `GuardWithIf` | Wrap body in if statement | Always legal | Generates `IfThenElse` predicate |
| `ShiftInwards` | Shift tail iterations inward | Pure vars only | Overlaps computations at boundary |
| `ShiftInwardsAndBlend` | ShiftInwards + blend overlaps | Updates only | Read-modify-write for overlaps |
| `Predicate` | Guard all loads/stores | Always legal | Generates predicated operations |
| `PredicateLoads` | Guard only loads | Innermost only | Partial predication |
| `PredicateStores` | Guard only stores | Innermost only | Partial predication |
| `RoundUpAndBlend` | RoundUp + blend extras | Updates only | Read-modify-write for extras |
| `Auto` | Compiler chooses strategy | - | Defaults based on context |

**TailStrategy Application**

```mermaid
flowchart TB
    Split["Split with TailStrategy"]
    ApplySplit["apply_split()\nApplySplit.h"]
    
    Split --> ApplySplit
    
    ApplySplit --> Check{"Check Strategy"}
    
    Check --> |"RoundUp"| Extend["Extend loop bounds:\nmax = ((max-min+factor)/factor)*factor + min"]
    Check --> |"GuardWithIf"| Guard["Add predicate:\nif (var < original_max) { body }"]
    Check --> |"ShiftInwards"| Shift["Shift min/max:\nAdjust bounds to fit factor"]
    Check --> |"Predicate"| Pred["Generate predicated loads/stores"]
    Check --> |"*Blend"| Blend["Generate blending logic:\nread, modify, write"]
```

**Race Condition Checking**

Blend strategies require special validation [src/Func.cpp:400-478]():
- Cannot use blend with parallel dimensions from same original dimension
- Checked in `check_for_race_conditions_in_split_with_blend()`

Sources: [src/Schedule.h:33-133](), [src/ApplySplit.h](), [src/Func.cpp:400-478]()

## Reduction Domain Scheduling

Reduction variables (RVars) require special scheduling considerations.

### rfactor

The `rfactor` directive splits a reduction into an intermediate and a final stage [src/Func.cpp:624-1016]().

**rfactor Transformation**

```mermaid
flowchart TB
    Original["f(x, y) = 0\nf(x, y) += g(r.x, r.y)"]
    User["f.update(0).rfactor(r.y, u)"]
    Validate["rfactor_validate_args():\n- Check associativity\n- Check commutativity if needed\n- Validate split structure"]
    CreateIntm["Create f_intm(x, y, u):\nf_intm(x, y, u) = 0\nf_intm(x, y, u) += g(r.x, u)"]
    ReplaceOrig["Replace f update:\nf(x, y) = 0\nf(x, y) += f_intm(x, y, r.y)"]
    Result["Two-stage reduction"]
    
    Original --> User
    User --> Validate
    Validate --> CreateIntm
    CreateIntm --> ReplaceOrig
    ReplaceOrig --> Result
```

The `rfactor` implementation:
1. Validates associativity using `prove_associativity()` [src/Associativity.h]()
2. Projects the reduction domain into preserved and intermediate parts
3. Creates an intermediate function with partial reductions
4. Replaces the original update with a merge operation

Sources: [src/Func.cpp:624-1016](), [src/Associativity.h]()

### atomic and allow_race_conditions

For parallel reduction updates, use `atomic()` [src/Func.cpp:2069-2080]():

```mermaid
flowchart TB
    Update["f(x) += expr(r)"]
    Parallel["update.parallel(r)"]
    Check{"Race Condition?"}
    
    Update --> Parallel
    Parallel --> Check
    
    Check --> |"Yes, use atomic"| Atomic["update.atomic()"]
    Check --> |"Yes, known safe"| Allow["update.allow_race_conditions()"]
    
    Atomic --> Validate["Validate associativity\nand commutativity"]
    Atomic --> Wrap["Wrap body in Atomic IR node"]
    
    Allow --> NoCheck["Skip validation"]
```

The `Atomic` IR node [src/IR.h]() wraps the update body and causes the `AddAtomicMutex` pass to insert synchronization.

Sources: [src/Func.cpp:482-546](), [src/Func.cpp:2069-2080]()

## Storage Scheduling

Storage scheduling controls memory layout and lifetime.

### Storage Dimensions

The `storage_dims` field [src/Schedule.h:257-266]() controls memory layout:

**Storage Layout Control**

```mermaid
flowchart TB
    User["f.reorder_storage(y, x, c)"]
    SetDims["Set FuncSchedule.storage_dims:\nvector<StorageDim>"]
    Lower["During StorageFlattening pass"]
    Permute["Permute allocation dimensions"]
    Result["Memory laid out as:\nfor c: for x: for y: ..."]
    
    User --> SetDims
    SetDims --> Lower
    Lower --> Permute
    Permute --> Result
```

**StorageDim Structure**

```mermaid
classDiagram
    class StorageDim {
        string var
        Expr alignment
        Expr bound
        Expr fold
    }
```

- `alignment`: Round dimension extent up to multiple [src/StorageFlattening.cpp:163-167]()
- `bound`: Explicit storage bound for dimension [src/StorageFlattening.cpp:149-162]()
- `fold`: Circular buffer size for dimension [src/StorageFolding.cpp]()

Sources: [src/Schedule.h:257-266](), [src/StorageFlattening.cpp:111-223](), [src/Func.cpp:2082-2188]()

### Memoization

The `memoize()` directive caches function results [src/Func.cpp:2190-2195]():

```mermaid
flowchart TB
    User["f.memoize()"]
    Set["Set FuncSchedule.memoized = true"]
    Lower["During MemoizeOps pass"]
    Wrap["Wrap realization in cache lookup/store"]
    
    User --> Set
    Set --> Lower
    Lower --> Wrap
```

Sources: [src/Func.cpp:2190-2195](), [src/Schedule.h:274-276]()

## Prefetch Directives

Prefetch directives insert software prefetch instructions to improve memory performance [src/Func.cpp:2197-2287]().

**Prefetch Structure**

```mermaid
flowchart TB
    User["stage.prefetch(buffer, at, from, offset, strategy)"]
    Create["Create PrefetchDirective:\n- func/param name\n- at: VarOrRVar\n- from: VarOrRVar\n- offset: Expr\n- strategy: PrefetchBoundStrategy"]
    Push["Push to StageSchedule.prefetches"]
    Lower["During InjectPrefetch pass"]
    Insert["Insert prefetch IR nodes"]
    
    User --> Create
    Create --> Push
    Push --> Lower
    Lower --> Insert
```

**PrefetchBoundStrategy**

| Strategy | Description |
|----------|-------------|
| `Clamp` | Clamp prefetch addresses to buffer bounds |
| `GuardWithIf` | Guard prefetch with bounds check |
| `NonFaulting` | Use non-faulting prefetch instructions |

Sources: [src/Func.cpp:2197-2287](), [src/PrefetchDirective.h]()

## Lowering: Schedule to IR

The `ScheduleFunctions` pass [src/ScheduleFunctions.cpp:470-1083]() converts schedules to loop nests.

**build_loop_nest Process**

```mermaid
flowchart TB
    Input["Function + Definition + Schedule"]
    BuildBody["Build Provide node\n(ScheduleFunctions.cpp:498)"]
    ApplySplits["Apply splits\n(ScheduleFunctions.cpp:229-264)"]
    BuildContainers["Build For/Let/If containers\n(ScheduleFunctions.cpp:276-330)"]
    SortContainers["Sort containers\n(ScheduleFunctions.cpp:332-407)"]
    WrapNest["Wrap in nested loops\n(ScheduleFunctions.cpp:410-424)"]
    DefineBounds["Define loop bounds\n(ScheduleFunctions.cpp:428-464)"]
    Output["Loop nest Stmt"]
    
    Input --> BuildBody
    BuildBody --> ApplySplits
    ApplySplits --> BuildContainers
    BuildContainers --> SortContainers
    SortContainers --> WrapNest
    WrapNest --> DefineBounds
    DefineBounds --> Output
```

The process:
1. Creates `Provide` node for the function's values
2. Applies all `Split` transformations via `apply_split()`
3. Builds `Container` objects for each `Dim` (For loops) and predicates (If statements)
4. Sorts containers to optimize bounds inference
5. Wraps body in nested loop structure
6. Defines loop min/max bounds as Let statements

Sources: [src/ScheduleFunctions.cpp:184-467](), [src/ScheduleFunctions.cpp:470-545]()

## Interaction with Other Halide Components

```mermaid
flowchart TD
    Schedule["Scheduling API"]
    Funcs["Func Definitions"]
    Pipeline["Pipeline Compilation"]
    IR["IR & Optimization"]
    CG["Code Generation"]
    
    Funcs --> |"Defines what to compute"| Schedule
    Schedule --> |"Defines how to compute"| Pipeline
    Pipeline --> |"Lowers using schedule"| IR
    IR --> |"Optimizes according to schedule"| CG
    
    subgraph "Key Interactions"
        direction TB
        Schedule --> |"Controls"| Layout["Loop Structure\n& Memory Layout"]
        Schedule --> |"Enables"| Transform["Transformations\n& Optimizations"]
        Schedule --> |"Determines"| Target["Target-Specific\nCode"]
    end
```

Sources: [src/Pipeline.cpp:494-564](), [src/ScheduleFunctions.cpp:172-455]()

## Conclusion

The Scheduling API is one of Halide's most powerful features, allowing developers to explore different performance optimization strategies without modifying the algorithm. This separation of concerns enables rapid experimentation with optimization strategies and portability across different hardware targets, while maintaining the correctness of the core algorithm.

Understanding the Scheduling API is essential for getting the most performance out of Halide. Different applications and target hardware may require different scheduling strategies to achieve optimal performance.

---

# Page: Generator Framework

# Generator Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Generator.cpp](src/Generator.cpp)
- [src/Generator.h](src/Generator.h)
- [src/Module.cpp](src/Module.cpp)
- [src/Module.h](src/Module.h)
- [test/generator/metadata_tester_aottest.cpp](test/generator/metadata_tester_aottest.cpp)
- [test/generator/metadata_tester_generator.cpp](test/generator/metadata_tester_generator.cpp)
- [test/generator/stubtest_aottest.cpp](test/generator/stubtest_aottest.cpp)
- [test/generator/stubtest_generator.cpp](test/generator/stubtest_generator.cpp)
- [test/generator/stubtest_jittest.cpp](test/generator/stubtest_jittest.cpp)
- [test/generator/stubuser_aottest.cpp](test/generator/stubuser_aottest.cpp)
- [test/generator/stubuser_generator.cpp](test/generator/stubuser_generator.cpp)

</details>



## Purpose and Scope

The Generator Framework provides a structured way to define reusable, parameterized Halide pipelines that can be compiled either ahead-of-time (AOT) or just-in-time (JIT). It encapsulates algorithm definition, input/output declarations, and compile-time parameters in a single C++ class, enabling type-safe interfaces and build system integration.

This document covers the Generator class system, Input/Output declarations, GeneratorParams, stub generation, and usage patterns. For information about the actual compilation process from Generators to executable code, see [Compilation Pipeline](#4). For runtime buffer management, see [Buffer Management API](#3.4). For build system integration details, see [CMake Build System](#2.1).

---

## Core Architecture

The Generator Framework centers around three main abstractions: the `Generator<T>` base class that defines pipelines, the Input/Output system that declares interfaces, and GeneratorParams that control compile-time behavior.

### Generator Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        GBase["GeneratorBase<br/>(Internal)"]
        NGI["NamesInterface"]
    end
    
    subgraph "User Code"
        UserGen["class MyGenerator : public Generator&lt;MyGenerator&gt;"]
    end
    
    subgraph "Registration System"
        Registry["GeneratorRegistry<br/>(ObjectInstanceRegistry)"]
        Factory["GeneratorFactory"]
        Provider["GeneratorFactoryProvider"]
    end
    
    subgraph "Interface Components"
        Input["Input&lt;T&gt;<br/>GeneratorInputBase"]
        Output["Output&lt;T&gt;<br/>GeneratorOutputBase"]
        GenParam["GeneratorParam&lt;T&gt;<br/>GeneratorParamBase"]
    end
    
    GBase --> UserGen
    NGI --> GBase
    UserGen -.contains.-> Input
    UserGen -.contains.-> Output
    UserGen -.contains.-> GenParam
    
    UserGen -.registered via.-> Registry
    Registry --> Factory
    Factory --> Provider
    
    Provider -.creates.-> UserGen
```

**Generator Class Hierarchy**

Sources: [src/Generator.h:1-259](), [src/Generator.h:1003-1150]()

---

## Generator Class Structure

A Generator is a C++ class that inherits from `Generator<T>` using CRTP (Curiously Recurring Template Pattern). Users declare public Input/Output/GeneratorParam members and implement the `generate()` method.

### Basic Generator Example

```cpp
class Blur : public Generator<Blur> {
public:
    // Inputs
    Input<Func> input{"input", UInt(16), 2};
    
    // Outputs
    Output<Func> output{"output", UInt(16), 2};
    
    void generate() {
        Var x, y;
        blur_x(x, y) = (input(x, y) + input(x+1, y) + input(x+2, y))/3;
        blur_y(x, y) = (blur_x(x, y) + blur_x(x, y+1) + blur_x(x, y+2))/3;
        output(x, y) = blur_y(x, y);
    }
    
    void schedule() {
        blur_y.split(y, y, yi, 8).parallel(y).vectorize(x, 8);
        blur_x.store_at(blur_y, y).compute_at(blur_y, yi).vectorize(x, 8);
    }
private:
    Var x, y, yi;
    Func blur_x, blur_y;
};
```

Sources: [src/Generator.h:15-31]()

### Generator Methods

| Method | Required | Purpose |
|--------|----------|---------|
| `generate()` | Yes | Define the algorithm and output Funcs |
| `schedule()` | No | Apply scheduling directives (if not using autoscheduler) |
| `configure()` | No | Dynamically add Inputs/Outputs or set types before `generate()` |

The `configure()` method is called before `generate()` and can examine GeneratorParams to conditionally add inputs/outputs or set unspecified types/dimensions.

Sources: [src/Generator.h:174-209]()

---

## Input and Output Declarations

Inputs and Outputs define the interface of a Generator. They appear as public members and are introspected to build the function signature.

### Input Types

```mermaid
graph LR
    InputT["Input&lt;T&gt;"]
    
    InputT --> InputFunc["Input&lt;Func&gt;<br/>ImageParam-like"]
    InputT --> InputBuffer["Input&lt;Buffer&lt;T,D&gt;&gt;<br/>Explicit type/dim"]
    InputT --> InputScalar["Input&lt;scalar&gt;<br/>int32_t, float, etc"]
    InputT --> InputExpr["Input&lt;Expr&gt;<br/>Untyped scalar"]
    InputT --> InputArray["Input&lt;T[]&gt;<br/>Dynamic array"]
    InputT --> InputFixedArray["Input&lt;T[N]&gt;<br/>Fixed array"]
```

**Input Type Hierarchy**

Sources: [src/Generator.h:43-127]()

### Input Declaration Patterns

| Declaration | Type | Dimensions | Meaning |
|-------------|------|------------|---------|
| `Input<Func> f{"f", Float(32), 2}` | Explicit | Explicit | Requires Float32, 2D Func |
| `Input<Func> f{"f", 2}` | Inferred | Explicit | Requires 2D Func, any type |
| `Input<Func> f{"f"}` | Inferred | Inferred | Any type, any dimensions |
| `Input<Buffer<uint8_t, 3>> b{"b"}` | Explicit | Explicit | Requires uint8, 3D buffer |
| `Input<Buffer<>> b{"b"}` | Inferred | Inferred | Any type, any dimensions |
| `Input<int32_t> i{"i", 42}` | N/A | N/A | Scalar with default value |
| `Input<Func[]> arr{"arr", 3}` | Inferred | Explicit | Array, size set later |
| `Input<Func[2]> arr{"arr", UInt(8), 3}` | Explicit | Explicit | Fixed size array |

Sources: [src/Generator.h:50-149]()

### Output Declaration Patterns

| Declaration | Type | Dimensions | Meaning |
|-------------|------|------------|---------|
| `Output<Func> f{"f", Float(32), 2}` | Explicit | Explicit | Produces Float32, 2D Func |
| `Output<Func> f{"f", 2}` | Inferred | Explicit | Produces 2D Func, type inferred from definition |
| `Output<Func> f{"f"}` | Inferred | Inferred | Type and dimensions inferred |
| `Output<Buffer<float, 3>> b{"b"}` | Explicit | Explicit | Produces float, 3D buffer |
| `Output<float> s{"s"}` | Explicit | N/A | Scalar output (0D Func) |
| `Output<Func[]> arr{"arr", Float(32), 3}` | Explicit | Explicit | Array, size set via resize() |

**Tuple Outputs**: Specify multiple types for tupled outputs:
```cpp
Output<Func> tupled{"tupled", {Float(32), UInt(8)}, 2};
```

Sources: [src/Generator.h:67-149](), [src/Generator.h:73-86]()

---

## GeneratorParam System

GeneratorParams are compile-time parameters that control code generation. They must be resolved before compilation and are specified via command-line flags (AOT) or programmatically (JIT).

### GeneratorParam Types

| Type | Example | Purpose |
|------|---------|---------|
| Arithmetic | `GeneratorParam<int32_t> size{"size", 10}` | Integer/float parameters |
| Boolean | `GeneratorParam<bool> vectorize{"vectorize", true}` | Enable/disable features |
| Enum | `GeneratorParam<Color> color{"color", Red, enum_map}` | Enumerated choices |
| Target | `GeneratorParam<Target> target{"target", Target()}` | Compilation target |
| Type | `GeneratorParam<Type> output_type{"output_type", Float(32)}` | Halide types |
| LoopLevel | `GeneratorParam<LoopLevel> level{"level", LoopLevel::root()}` | Scheduling levels |
| String | `GeneratorParam<std::string> expr{"expr", ""}` | String parameters |

### Arithmetic GeneratorParam with Bounds

```cpp
GeneratorParam<int32_t> tile_size{
    "tile_size",  // name
    16,           // default
    8,            // min
    64            // max
};
```

Sources: [src/Generator.h:954-1000]()

### Built-in GeneratorParams

Every Generator implicitly has two GeneratorParams:

```cpp
GeneratorParam<Target> target{"target", Target()};
GeneratorParam<AutoschedulerParams> autoscheduler{"autoscheduler", {}};
```

- `target`: Read-only during generation, specifies the compilation target
- `autoscheduler`: Controls automatic scheduling; if `autoscheduler["name"]` is set, the Generator should only provide estimates, not manual scheduling

Sources: [src/Generator.h:211-231]()

---

## Generator Lifecycle

The Generator lifecycle progresses through distinct phases: construction, configuration, generation, and compilation.

```mermaid
graph TD
    Start["Generator Creation"]
    
    Start --> Construct["Constructor<br/>Initialize Input/Output/GeneratorParam<br/>members"]
    Construct --> SetParams["Set GeneratorParams<br/>(from command-line or API)"]
    SetParams --> Configure["configure() [optional]<br/>Examine params, add dynamic<br/>inputs/outputs, set types"]
    Configure --> BindInputs["Bind Inputs<br/>(for JIT Stubs or Callables)"]
    BindInputs --> Generate["generate()<br/>Define algorithm,<br/>assign Output Funcs"]
    Generate --> Schedule["schedule() [optional]<br/>Apply scheduling directives<br/>(if not using autoscheduler)"]
    Schedule --> BuildPipeline["Build Pipeline<br/>Construct Pipeline from Outputs"]
    BuildPipeline --> Compile["Compile<br/>Module::compile() or<br/>Pipeline::compile_to_*()"]
    
    Compile --> AOT["AOT: Object files,<br/>headers, stubs"]
    Compile --> JIT["JIT: In-memory<br/>execution"]
```

**Generator Lifecycle Phases**

Sources: [src/Generator.cpp:1-20](), [src/Generator.h:174-209]()

### Phase Details

1. **Construction**: Generator object created, members initialized with defaults
2. **SetParams**: GeneratorParams set from command-line flags or API calls
3. **Configure**: Optional `configure()` method examines params, can call `add_input<>()`, `add_output<>()`, or `set_type()`/`set_dimensions()` on unspecified Inputs/Outputs
4. **BindInputs**: For JIT usage, concrete Funcs/Buffers are bound to Inputs
5. **Generate**: Required `generate()` method defines algorithm and assigns all Outputs
6. **Schedule**: Optional `schedule()` method applies scheduling directives (skipped if using autoscheduler)
7. **BuildPipeline**: System constructs Pipeline from Output Funcs
8. **Compile**: Pipeline compiled to target architecture

Sources: [src/Generator.h:174-209]()

---

## Registration and Discovery

Generators are registered globally using the `HALIDE_REGISTER_GENERATOR` macro, enabling discovery by name.

### Registration Macro

```cpp
HALIDE_REGISTER_GENERATOR(ClassName, registered_name)
HALIDE_REGISTER_GENERATOR(ClassName, registered_name, StubNamespace::StubClass)
```

- `ClassName`: The C++ class name
- `registered_name`: String identifier for command-line tools and factory lookup
- `StubNamespace::StubClass`: Optional fully-qualified name for generated stub

Example:
```cpp
class MyGen : public Generator<MyGen> { /* ... */ };
HALIDE_REGISTER_GENERATOR(MyGen, my_generator)
```

Sources: [src/Generator.h:233-249]()

### Generator Factory System

```mermaid
graph TB
    CLI["Command-line:<br/>generate_filter_main()"]
    API["API:<br/>create_callable_from_generator()"]
    Stub["Stub:<br/>StubClass::generate()"]
    
    CLI --> Provider["GeneratorFactoryProvider"]
    API --> Provider
    Stub --> DirectFactory["halide_register_generator::<br/>generator_name_ns::factory()"]
    
    Provider --> Registry["get_registered_generators()"]
    Registry --> Factory["GeneratorRegistry::create()"]
    Factory --> Instance["Generator Instance"]
    
    DirectFactory --> Instance
```

**Generator Factory and Registration System**

Sources: [src/Generator.h:327-363](), [src/Generator.cpp:358-363]()

### Factory Provider Interface

The `GeneratorFactoryProvider` interface allows customization of generator discovery:

```cpp
class GeneratorFactoryProvider {
    virtual std::vector<std::string> enumerate() const = 0;
    virtual AbstractGeneratorPtr create(
        const std::string &name,
        const GeneratorContext &context) const = 0;
};
```

The default implementation (`get_registered_generators()`) returns all generators registered via `HALIDE_REGISTER_GENERATOR`.

Sources: [src/Generator.h:327-352]()

---

## Stub System

Stubs provide a type-safe C++ interface for calling Generators in JIT mode. The build system generates `.stub.h` files from Generator definitions.

### Stub File Generation

For a Generator registered as `my_gen`, the build system generates `my_gen.stub.h` containing:

```cpp
class MyGenStub final : public Halide::NamesInterface {
public:
    struct Inputs final { /* Input members */ };
    struct GeneratorParams final { /* GeneratorParam members */ };
    struct Outputs final { /* Output members */ };
    
    static Outputs generate(
        const GeneratorContext& context,
        const Inputs& inputs,
        const GeneratorParams& params = GeneratorParams()
    );
};
```

Sources: [src/Generator.cpp:126-594]()

### Stub Usage Pattern

```cpp
#include "blur.stub.h"

// Define inputs
Buffer<uint8_t, 2> input = /* ... */;

// Call via stub
BlurStub::Inputs inputs;
inputs.input = input;

BlurStub::GeneratorParams params;
params.tile_size = 16;

BlurStub::Outputs outputs = BlurStub::generate(
    GeneratorContext(get_jit_target_from_environment()),
    inputs,
    params
);

// Use outputs
Buffer<uint8_t, 2> result = outputs.output.realize({1024, 1024});
```

Sources: [test/generator/stubtest_jittest.cpp:1-116]()

### Stub Output Structure

The generated `Outputs` struct contains:
- All Output members (as Func or Buffer<>)
- `Target target` field with the compilation target
- For single Func outputs: `operator Func()` and `operator()` overloads
- For single Func outputs: `get_pipeline()` and `realize()` methods

Sources: [src/Generator.cpp:302-493]()

---

## AOT Compilation

Generators can be compiled ahead-of-time to produce object files, headers, and registration code.

### Command-Line Tool

The `generate_filter_main()` function provides a command-line interface:

```bash
generator -g generator_name -f function_name \
  -o output_dir \
  -e c_header,static_library,registration \
  target=x86-64-linux \
  param1=value1 param2=value2
```

Key flags:
- `-g GENERATOR_NAME`: Generator to compile
- `-f FUNCTION_NAME`: Output function name
- `-o OUTPUT_DIR`: Output directory
- `-e EMIT_OPTIONS`: Comma-separated output types
- `-r RUNTIME_NAME`: Generate standalone runtime
- `-n FILE_BASE_NAME`: Base name for output files

Sources: [src/Generator.cpp:649-857]()

### Output File Types

| OutputFileType | Extension | Description |
|----------------|-----------|-------------|
| `c_header` | `.h` | C header with function declaration |
| `static_library` | `.a` or `.lib` | Static library (COFF/GNU/BSD format) |
| `object` | `.o` or `.obj` | Object file |
| `assembly` | `.s` | Assembly listing |
| `bitcode` | `.bc` | LLVM bitcode |
| `cpp_stub` | `.stub.h` | C++ stub for JIT usage |
| `registration` | `.registration.cpp` | Auto-registration code |
| `schedule` | `.schedule.h` | Auto-generated schedule |

Sources: [src/Module.h:25-48](), [src/Module.cpp:30-59]()

---

## JIT Compilation via Callable

The `create_callable_from_generator()` API provides JIT compilation without stubs.

### Callable Example

```cpp
GeneratorContext context(get_jit_target_from_environment());

GeneratorParamsMap params = {
    {"input.type", "uint8"},
    {"input.dim", "3"},
    {"tile_size", "16"}
};

Callable my_callable = create_callable_from_generator(
    context, 
    "my_generator", 
    params
);

// Call with buffers
Buffer<uint8_t, 3> input(32, 32, 3);
Buffer<float, 3> output(32, 32, 3);
int result = my_callable(input, output);
```

### Type-Safe std::function Wrapper

```cpp
auto typed_fn = my_callable.make_std_function<
    Buffer<uint8_t, 3>,  // inputs...
    Buffer<float, 3>     // outputs...
>();

int result = typed_fn(input, output);
```

Sources: [test/generator/stubtest_jittest.cpp:118-192]()

---

## Array Inputs and Outputs

Generators support both fixed-size and dynamic-size arrays of Inputs and Outputs.

### Array Declaration Patterns

```cpp
// Fixed-size arrays
Input<Func[3]> inputs{"inputs", Float(32), 2};
Output<Buffer<float, 3>[2]> outputs{"outputs"};

// Dynamic-size arrays (size set in configure() or generate())
Input<Func[]> inputs{"inputs", Float(32), 2};
Output<Func[]> outputs{"outputs", Float(32), 2};

void configure() {
    // For dynamic arrays, size must be set
    inputs.resize(input_count);
    outputs.resize(output_count);
}

void generate() {
    // Access via operator[]
    for (size_t i = 0; i < inputs.size(); ++i) {
        outputs[i](x, y) = inputs[i](x, y) + 1;
    }
}
```

### Array Size Resolution

| Array Type | AOT | JIT (Stub) | JIT (Callable) |
|------------|-----|------------|----------------|
| Fixed `T[N]` | Known at compile-time | Known at compile-time | Known at compile-time |
| Dynamic `T[]` Input | Must specify via GeneratorParam | Inferred from std::vector size | Must specify via GeneratorParam |
| Dynamic `T[]` Output | Must call resize() or specify via GeneratorParam | Must call resize() or specify via GeneratorParam | Must call resize() or specify via GeneratorParam |

Sources: [src/Generator.h:100-149](), [test/generator/metadata_tester_generator.cpp:32-50]()

---

## Metadata and Function Info

Generators produce metadata describing their interface, accessible at runtime via the `_metadata()` function.

### Generated Metadata Structure

For each compiled Generator, three functions are generated:

```cpp
extern "C" {
    // Main entry point (takes void** argv array)
    int function_name_argv(void **args);
    
    // Metadata accessor
    const halide_filter_metadata_t* function_name_metadata();
    
    // Registration (if LinkageType::ExternalPlusMetadata)
    void halide_register_argv_and_metadata(...);
}
```

### halide_filter_metadata_t Contents

```cpp
struct halide_filter_metadata_t {
    int32_t version;
    int32_t num_arguments;
    const halide_filter_argument_t* arguments;
    const char* target;
    const char* name;
};

struct halide_filter_argument_t {
    const char* name;
    halide_argument_kind_t kind;  // input_scalar, input_buffer, output_buffer
    int32_t dimensions;
    halide_type_t type;
    const halide_scalar_value_t* scalar_def;      // default value
    const halide_scalar_value_t* scalar_min;      // min constraint
    const halide_scalar_value_t* scalar_max;      // max constraint
    const halide_scalar_value_t* scalar_estimate; // estimate for autoscheduler
    const int64_t* const* buffer_estimates;       // {min, extent} per dimension
};
```

Sources: [test/generator/metadata_tester_aottest.cpp:156-194]()

---

## Build System Integration

### CMake Integration

The `add_halide_library()` CMake function compiles Generators:

```cmake
add_halide_library(my_filter FROM my_generator
    GENERATOR my_gen
    FUNCTION_NAME my_filter
    PARAMS tile_size=16 vectorize=true
    TARGETS host target-features
)

# Use in application
add_executable(my_app main.cpp)
target_link_libraries(my_app PRIVATE my_filter)
```

Generated artifacts:
- `my_filter.a` (or `.lib` on Windows)
- `my_filter.h` - C header
- `my_filter.stub.h` - JIT stub
- `my_filter.registration.cpp` - Auto-registration

Sources: [src/Generator.h:1-259]()

### Generator Naming Rules

All Generator, Input, Output, and GeneratorParam names must match the regex `[A-Za-z][A-Za-z_0-9]*` with additional restrictions:
- Must start with a letter (not underscore)
- No consecutive underscores
- Cannot be `generator_params` (reserved for Python bindings)

Sources: [src/Generator.cpp:54-79]()

---

## Advanced Features

### Estimates for Autoscheduling

Generators provide bounds estimates to guide autoschedulers:

```cpp
void generate() {
    // Buffer estimates: dimension, min, extent
    input.set_estimate(Halide::_0, 0, 1024);
    input.dim(1).set_estimate(0, 768);
    
    // Scalar estimates
    threshold.set_estimate(0.5f);
    
    // Output estimates
    output
        .set_estimate(x, 0, 1024)
        .set_estimate(y, 0, 768)
        .bound(c, 0, 3);  // bound() also sets estimate
}
```

Sources: [test/generator/metadata_tester_generator.cpp:139-169]()

### Type and Dimension Inference

Unspecified Input/Output types and dimensions can be:
1. Set explicitly in `configure()` via `set_type()` and `set_dimensions()`
2. Inferred from usage in JIT Stub mode
3. Must be specified via GeneratorParam for AOT compilation

```cpp
Input<Buffer<>> untyped{"untyped"};  // Type and dims unspecified

void configure() {
    // For AOT, must set explicitly or via GeneratorParam
    untyped.set_type(UInt(8));
    untyped.set_dimensions(3);
}
```

Sources: [src/Generator.h:56-98]()

### Dynamic Input/Output Addition

The `configure()` method can dynamically add Inputs/Outputs:

```cpp
GeneratorParam<int32_t> input_count{"input_count", 3};

void configure() {
    for (int i = 0; i < input_count; ++i) {
        extra_inputs.push_back(
            add_input<Func>("input_" + std::to_string(i), Float(32), 2)
        );
    }
}

void generate() {
    for (auto* input : extra_inputs) {
        // use input...
    }
}

private:
    std::vector<Input<Func>*> extra_inputs;
```

Sources: [src/Generator.h:174-209]()

---

## Complete Example: Using a Generator

### Generator Definition

```cpp
// my_generator.cpp
class MyPipeline : public Generator<MyPipeline> {
public:
    GeneratorParam<int> tile_size{"tile_size", 8};
    GeneratorParam<bool> vectorize{"vectorize", true};
    
    Input<Buffer<uint8_t, 2>> input{"input"};
    Input<float> scale{"scale", 1.0f};
    
    Output<Buffer<float, 2>> output{"output"};
    
    void generate() {
        Var x("x"), y("y");
        output(x, y) = cast<float>(input(x, y)) * scale;
    }
    
    void schedule() {
        if (!using_autoscheduler()) {
            output.tile(x, y, xi, yi, tile_size, tile_size);
            if (vectorize) {
                output.vectorize(xi, 8);
            }
        }
    }
private:
    Var x, y, xi, yi;
};

HALIDE_REGISTER_GENERATOR(MyPipeline, my_pipeline)
```

### AOT Usage

```bash
# Compile
./my_generator -g my_pipeline -f my_fn \
  -o . -e static_library,c_header \
  target=host tile_size=16 vectorize=true

# In application
#include "my_fn.h"
Buffer<uint8_t, 2> in(1024, 768);
Buffer<float, 2> out(1024, 768);
my_fn(in, 2.0f, out);
```

### JIT Usage via Stub

```cpp
#include "my_pipeline.stub.h"

Buffer<uint8_t, 2> input(1024, 768);

MyPipeline::Inputs inputs;
inputs.input = input;
inputs.scale = 2.0f;

MyPipeline::GeneratorParams params;
params.tile_size = 16;
params.vectorize = true;

auto outputs = MyPipeline::generate(
    GeneratorContext(get_jit_target_from_environment()),
    inputs,
    params
);

Buffer<float, 2> result = outputs.output.realize({1024, 768});
```

Sources: [test/generator/stubtest_generator.cpp:1-110](), [test/generator/stubuser_generator.cpp:1-115]()

---

# Page: Buffer Management API

# Buffer Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Buffer.h](src/Buffer.h)
- [src/CPlusPlusMangle.cpp](src/CPlusPlusMangle.cpp)
- [src/CPlusPlusMangle.h](src/CPlusPlusMangle.h)
- [src/Type.cpp](src/Type.cpp)
- [src/Type.h](src/Type.h)
- [src/runtime/HalideBuffer.h](src/runtime/HalideBuffer.h)
- [test/correctness/halide_buffer.cpp](test/correctness/halide_buffer.cpp)

</details>



## Purpose and Scope

The Buffer Management API provides user-facing C++ classes for creating, managing, and manipulating multidimensional arrays (buffers) in Halide. This API handles memory allocation, type safety, dimensionality checking, and host/device synchronization for both input and output data.

This page covers:
- `Halide::Buffer<T, Dims>` - The named wrapper for pipeline inputs/outputs
- `Halide::Runtime::Buffer<T, Dims, InClassDimStorage>` - The runtime buffer implementation
- Memory management, reference counting, and allocation strategies
- Buffer operations (cropping, slicing, transposing, etc.)
- Host/device synchronization for GPU execution

For information about the low-level runtime buffer structure (`halide_buffer_t`) and device interfaces, see [Device Interface Abstraction](#7.2). For the type system underlying buffer types, see [Type System and C++ Mangling](#5.4).

---

## Core Buffer Types

### Type Hierarchy

```mermaid
graph TB
    subgraph "User API Layer"
        BufT["Halide::Buffer&lt;T, Dims&gt;<br/>Named wrapper"]
    end
    
    subgraph "Runtime Layer"
        RtBuf["Halide::Runtime::Buffer&lt;T, Dims, InClassDimStorage&gt;<br/>Core implementation"]
    end
    
    subgraph "C Runtime Layer"
        HalideBuf["halide_buffer_t<br/>C struct"]
        HalideDim["halide_dimension_t[]<br/>Shape storage"]
        AllocHdr["AllocationHeader<br/>ref_count, deallocate_fn"]
        DevRef["DeviceRefCount<br/>Device ownership tracking"]
    end
    
    BufT -->|"wraps via<br/>IntrusivePtr"| BufferContents["Internal::BufferContents<br/>name + Runtime::Buffer"]
    BufferContents -->|contains| RtBuf
    RtBuf -->|contains| HalideBuf
    RtBuf -->|owns| AllocHdr
    RtBuf -->|owns| DevRef
    HalideBuf -->|references| HalideDim
    
    style BufT fill:#e1f5ff
    style RtBuf fill:#ffe1e1
    style HalideBuf fill:#e1ffe1
```

**Sources:** [src/Buffer.h:110-124](), [src/runtime/HalideBuffer.h:219-258]()

### Halide::Runtime::Buffer

The core runtime buffer class provides all buffer functionality with minimal overhead. It uses stack storage for small dimensionalities and heap allocation only when necessary.

**Template Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `T` | `void` | Element type (use `void` for runtime-determined types) |
| `Dims` | `AnyDims` (-1) | Static dimensionality (use `AnyDims` for runtime dimensions) |
| `InClassDimStorage` | 4 | Maximum dimensions stored in-class (larger allocates heap) |

**Key Members:**

```
halide_buffer_t buf                  // Underlying C structure
halide_dimension_t shape[InClassDimStorage]  // In-class dimension storage
AllocationHeader *alloc              // Ownership of host allocation
DeviceRefCount *dev_ref_count        // Device allocation ownership
```

**Sources:** [src/runtime/HalideBuffer.h:219-283]()

### Halide::Buffer

A named wrapper around `Runtime::Buffer` that uses reference counting via `IntrusivePtr`. This is the preferred interface for user code as it provides automatic memory management and named buffers for debugging.

**Key Differences from Runtime::Buffer:**

- Adds a `name` field for debugging and error messages
- Uses shared ownership (reference counted) instead of unique ownership
- Provides macro-based forwarding to underlying `Runtime::Buffer` methods
- Automatically generates unique names if not specified

**Sources:** [src/Buffer.h:110-158](), [src/Buffer.h:18-24]()

---

## Buffer Construction

### Construction Patterns

```mermaid
graph LR
    subgraph "From Dimensions"
        DimCtor["Buffer&lt;T&gt;(w, h, c)"]
        VecCtor["Buffer&lt;T&gt;(vector&lt;int&gt; sizes)"]
        ShapeCtor["Buffer&lt;T&gt;(halide_dimension_t*)"]
    end
    
    subgraph "From Existing Data"
        DataCtor["Buffer&lt;T&gt;(T* data, w, h)"]
        WrapCtor["Buffer(halide_buffer_t&)"]
        ArrayCtor["Buffer(T array[N][M])"]
    end
    
    subgraph "Factory Methods"
        Scalar["Buffer::make_scalar()"]
        Interleaved["Buffer::make_interleaved(w,h,c)"]
        WithShape["Buffer::make_with_shape_of(other)"]
    end
    
    DimCtor --> Alloc["Allocates memory"]
    VecCtor --> Alloc
    ShapeCtor --> Alloc
    
    DataCtor --> Wrap["Wraps external memory"]
    WrapCtor --> Wrap
    ArrayCtor --> Wrap
    
    Scalar --> Special["Special layouts"]
    Interleaved --> Special
    WithShape --> Special
    
    style Alloc fill:#e1f5ff
    style Wrap fill:#ffe1e1
    style Special fill:#e1ffe1
```

**Sources:** [src/Buffer.h:208-358](), [src/runtime/HalideBuffer.h:694-811]()

### Common Construction Examples

**Allocating a new buffer:**
```cpp
Buffer<float> a(100, 80, 3);           // 100x80x3 float buffer
Buffer<uint8_t> b({640, 480});         // From vector of sizes
Buffer<> c(type_of<int>(), 50, 50);    // Dynamic type (void*)
```

**Wrapping existing data:**
```cpp
float data[100];
Buffer<float> wrapped(data, 100);      // Non-owning wrapper

halide_buffer_t raw = ...;
Buffer<uint8_t> from_c(raw);           // From C structure
```

**Special layouts:**
```cpp
Buffer<float> scalar = Buffer<float>::make_scalar();
Buffer<uint8_t> interleaved = Buffer<uint8_t>::make_interleaved(640, 480, 3);
Buffer<int> same_shape = Buffer<int>::make_with_shape_of(other_buffer);
```

**Sources:** [src/Buffer.h:208-358](), [test/correctness/halide_buffer.cpp:109-143]()

---

## Memory Management

### Reference Counting Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Allocated: allocate() or ctor
    Allocated --> RefCount1: alloc->ref_count = 1
    RefCount1 --> RefCountN: copy/assign increments
    RefCountN --> RefCount1: destructor decrements
    RefCount1 --> Deallocated: ref_count reaches 0
    Deallocated --> [*]: deallocate_fn called
    
    RefCount1 --> DeviceAlloc: device_malloc()
    DeviceAlloc --> DevRefCount1: dev_ref_count->count = 1
    DevRefCount1 --> DevRefCountN: copy increments
    DevRefCountN --> DevRefCount1: destructor decrements
    DevRefCount1 --> DeviceFree: count reaches 0
    DeviceFree --> RefCount1: device_free called
```

**Sources:** [src/runtime/HalideBuffer.h:166-191](), [src/runtime/HalideBuffer.h:285-375]()

### AllocationHeader Structure

Manages host memory allocations with reference counting and custom deallocators:

| Field | Type | Purpose |
|-------|------|---------|
| `deallocate_fn` | `void (*)(void*)` | Custom deallocation function (or `free`) |
| `ref_count` | `std::atomic<int>` | Reference count (starts at 1) |

The header is placed immediately before the user-visible buffer data in memory, allowing single allocation for both metadata and data.

**Sources:** [src/runtime/HalideBuffer.h:164-174]()

### DeviceRefCount and Ownership

Tracks device-side allocations with ownership semantics:

```cpp
struct DeviceRefCount {
    std::atomic<int> count{1};        // Reference count
    BufferDeviceOwnership ownership;   // How to free
};

enum struct BufferDeviceOwnership : int {
    Allocated,              // halide_device_free on cleanup
    WrappedNative,          // halide_device_detach_native
    Unmanaged,              // No cleanup
    AllocatedDeviceAndHost, // device_and_host_free
    Cropped,                // halide_device_release_crop
};
```

**Sources:** [src/runtime/HalideBuffer.h:176-191](), [src/runtime/HalideBuffer.h:327-375]()

### Memory Allocation Strategies

**Default allocation (with alignment):**

The default allocator ensures 128-byte alignment using either `aligned_alloc()` (when available) or manual padding:

1. Allocates extra space for `AllocationHeader` + alignment
2. Places `AllocationHeader` at aligned boundary
3. Places buffer data at next aligned boundary

Platform-specific behavior controlled by `HALIDE_RUNTIME_BUFFER_USE_ALIGNED_ALLOC`.

**Sources:** [src/runtime/HalideBuffer.h:49-115](), [src/runtime/HalideBuffer.h:894-952]()

**Custom allocators:**

```cpp
void *my_alloc(size_t size) { /* ... */ }
void my_free(void *ptr) { /* ... */ }

// Per-buffer allocator
buffer.allocate(my_alloc, my_free);

// Global default allocator
Buffer<>::set_default_allocate_fn(my_alloc);
Buffer<>::set_default_deallocate_fn(my_free);
```

**Sources:** [src/runtime/HalideBuffer.h:727-732](), [src/runtime/HalideBuffer.h:158-161]()

---

## Type System and Dimensionality

### Template Parameter Semantics

**Element Type (`T`):**

- **Concrete type** (e.g., `float`, `uint8_t`): Compile-time type checking, `has_static_halide_type == true`
- **`void` or `const void`**: Runtime type checking, type stored in `buf.type`
- **Const propagation**: `Buffer<const T>` cannot be converted to `Buffer<T>`

**Dimensionality (`Dims`):**

- **Static** (e.g., `Buffer<float, 3>`): Compile-time dimension checking, no runtime overhead
- **`AnyDims`** (default): Runtime dimension checking, flexible but checked at runtime
- **Conversion rules**: `Buffer<T, 3>` can convert to `Buffer<T, AnyDims>`, but not vice versa without runtime check

**Sources:** [src/runtime/HalideBuffer.h:237-283](), [src/Buffer.h:113-159]()

### Type Conversion Matrix

| From → To | `Buffer<T>` | `Buffer<const T>` | `Buffer<void>` | `Buffer<const void>` |
|-----------|-------------|-------------------|----------------|---------------------|
| `Buffer<T>` | ✓ | ✓ | ✓ | ✓ |
| `Buffer<const T>` | ✗ | ✓ | ✗ | ✓ |
| `Buffer<void>` | Runtime check | Runtime check | ✓ | ✓ |
| `Buffer<const void>` | ✗ | Runtime check | ✗ | ✓ |

**Sources:** [src/Buffer.h:129-154](), [src/runtime/HalideBuffer.h:716-762]()

### Static vs Dynamic Dimensions

```mermaid
graph TB
    subgraph "Static Dimensions"
        S2["Buffer&lt;float, 2&gt;"]
        S3["Buffer&lt;int, 3&gt;"]
        S0["Buffer&lt;float, 0&gt; (scalar)"]
    end
    
    subgraph "Dynamic Dimensions"
        Dyn["Buffer&lt;float, AnyDims&gt;<br/>or Buffer&lt;float&gt;"]
    end
    
    subgraph "Compile-Time Operations"
        CompSlice["sliced() returns Buffer&lt;T, Dims-1&gt;"]
        CompEmbed["embedded() returns Buffer&lt;T, Dims+1&gt;"]
    end
    
    subgraph "Runtime Operations"
        RunSlice["slice() modifies dimensions"]
        RunEmbed["embed() modifies dimensions"]
    end
    
    S2 -->|"Can convert"| Dyn
    S3 -->|"Can convert"| Dyn
    Dyn -->|"Runtime check"| S2
    
    S2 --> CompSlice
    S3 --> CompSlice
    Dyn --> RunSlice
    
    S2 --> CompEmbed
    Dyn --> RunEmbed
    
    style S2 fill:#e1f5ff
    style CompSlice fill:#ffe1e1
    style RunSlice fill:#e1ffe1
```

**Static dimensionality benefits:**
- Compile-time dimension checking
- Return type deduction for `sliced()` and `embedded()`
- No runtime dimension checks

**Dynamic dimensionality benefits:**
- Can use `slice()` and `embed()` to modify dimensions at runtime
- More flexible for generic code
- Required for cropped/sliced buffers

**Sources:** [src/runtime/HalideBuffer.h:274-283](), [test/correctness/halide_buffer.cpp:168-225]()

---

## Buffer Operations

### Dimension Access

**Reading dimension properties:**

```cpp
Buffer<float> buf(100, 80, 3);

// Via Dimension helper class
Dimension dim0 = buf.dim(0);
int min = dim0.min();      // Typically 0
int extent = dim0.extent(); // 100
int stride = dim0.stride(); // 1
int max = dim0.max();      // min + extent - 1

// Direct access (deprecated)
int w = buf.extent(0);
int h = buf.extent(1);
```

**Sources:** [src/runtime/HalideBuffer.h:574-647]()

### Element Access

```mermaid
graph LR
    subgraph "Access Methods"
        Op["operator()(x, y, z)"]
        OpPtr["operator()(const int* pos)"]
        OpScalar["operator()() for scalars"]
    end
    
    subgraph "Pointer Arithmetic"
        Begin["begin() - lowest address"]
        End["end() - one past highest"]
        Data["data() - arbitrary element"]
    end
    
    Op --> Check{"HALIDE_RUNTIME_BUFFER_CHECK_INDICES"}
    Check -->|"1"| Validate["Assert bounds"]
    Check -->|"0"| Direct["Direct access"]
    
    Begin --> Iterate["for (T* p = begin(); p != end(); ++p)"]
    
    style Op fill:#e1f5ff
    style Check fill:#ffe1e1
```

**Examples:**

```cpp
Buffer<float> buf(100, 80, 3);
buf(10, 20, 1) = 3.14f;           // Set value
float val = buf(10, 20, 1);       // Get value

// Pointer iteration (for planar data)
for (float* p = buf.begin(); p != buf.end(); ++p) {
    *p *= 2.0f;
}

// Position array
int pos[3] = {10, 20, 1};
float val2 = buf(pos);
```

**Sources:** [src/runtime/HalideBuffer.h:671-680](), [src/runtime/HalideBuffer.h:1304-1394]()

### Cropping and Slicing

```mermaid
graph TB
    subgraph "Original Buffer"
        Orig["Buffer(100, 80, 3)<br/>x: [0, 100)<br/>y: [0, 80)<br/>c: [0, 3)"]
    end
    
    subgraph "Cropping Operations"
        Crop1["cropped(0, 20, 60)<br/>x: [20, 80)<br/>Same dimensions"]
        Crop2["cropped({{0,20,60}, {1,10,40}})<br/>x: [20, 80)<br/>y: [10, 50)<br/>Same dimensions"]
    end
    
    subgraph "Slicing Operations"
        Slice["sliced(2, 1)<br/>x: [0, 100)<br/>y: [0, 80)<br/>Dims: 2"]
    end
    
    subgraph "Embedding Operations"
        Embed["embedded(1, 5)<br/>x: [0, 100)<br/>new: [0, 5)<br/>y: [0, 80)<br/>c: [0, 3)<br/>Dims: 4"]
    end
    
    Orig --> Crop1
    Orig --> Crop2
    Orig --> Slice
    Orig --> Embed
    
    style Orig fill:#e1f5ff
    style Crop1 fill:#ffe1e1
    style Slice fill:#e1ffe1
```

**Cropping** - Extract a subregion (preserves dimensions):

```cpp
Buffer<float> full(100, 80, 3);
Buffer<float> window = full.cropped(0, 20, 60);  // x: [20, 80)
Buffer<float> rect = full.cropped({{0, 20, 60}, {1, 10, 40}});  // x: [20, 80), y: [10, 50)
```

**Slicing** - Fix one dimension (reduces dimensions):

```cpp
Buffer<float, 3> full(100, 80, 3);
Buffer<float, 2> plane = full.sliced(2, 1);  // Fix channel=1, get 2D slice
Buffer<float, 1> line = plane.sliced(1, 40);  // Fix y=40, get 1D slice
```

**Embedding** - Add a dimension:

```cpp
Buffer<float, 0> scalar = Buffer<float>::make_scalar();
Buffer<float, 1> vec = scalar.embedded(0, 10);  // Add dimension of extent 10
```

**Sources:** [src/runtime/HalideBuffer.h:1415-1579](), [test/correctness/halide_buffer.cpp:187-224]()

### Transformation Operations

**Translation** - Shift min coordinates:

```cpp
Buffer<float> buf(100, 80);
buf.set_min(10, 20);        // Now [10, 110) x [20, 100)
buf.translate({-10, -20});  // Back to [0, 100) x [0, 80)
```

**Transposition** - Reorder dimensions:

```cpp
Buffer<float> planar(100, 80, 3);    // x, y, c
planar.transpose(1, 2);               // x, c, y
planar.transpose({2, 0, 1});          // c, x, y (interleaved)
```

**Sources:** [src/runtime/HalideBuffer.h:1647-1713]()

### For-Each Iteration

**Element iteration:**

```cpp
buf.for_each_element([&](int x, int y, int c) {
    buf(x, y, c) = x + 100.0f * y + 10000.0f * c;
});
```

**Value iteration:**

```cpp
// Modify values in-place
buf.for_each_value([&](float &val) {
    val *= 2.0f;
});

// Operate on multiple buffers
a.for_each_value([&](float &a_val, const float &b_val, float &c_val) {
    c_val = a_val + b_val;
}, b, c);
```

**Sources:** [src/runtime/HalideBuffer.h:1834-2036](), [test/correctness/halide_buffer.cpp:269-304]()

---

## Host/Device Synchronization

### Device Memory Model

```mermaid
stateDiagram-v2
    [*] --> HostOnly: Initial allocation
    HostOnly --> HostAndDevice: device_malloc()
    HostAndDevice --> HostDirty: Modify on host
    HostAndDevice --> DeviceDirty: Modify on device
    
    HostDirty --> HostAndDevice: copy_to_device()
    DeviceDirty --> HostAndDevice: copy_to_host()
    
    HostAndDevice --> HostOnly: device_free()
    HostDirty --> HostOnly: device_free()
    DeviceDirty --> Error: Cannot free dirty device!
    
    note right of DeviceDirty
        Must copy_to_host() before
        freeing if host allocation exists
    end note
```

**Sources:** [src/runtime/HalideBuffer.h:327-375](), [src/runtime/HalideBuffer.h:2196-2410]()

### Device Interface API

**Allocation and copying:**

```cpp
Buffer<float> buf(1024, 1024);

// Allocate on GPU (requires device interface)
buf.device_malloc(DeviceAPI::CUDA);

// Copy data to device
buf.copy_to_device(DeviceAPI::CUDA);

// After GPU computation, copy back
buf.copy_to_host();

// Deallocate device memory
buf.device_free();
```

**Wrapping native handles:**

```cpp
uint64_t native_handle = ...;  // e.g., cudaMalloc result
buf.device_wrap_native(DeviceAPI::CUDA, native_handle);

// Later, detach without freeing
buf.device_detach_native();
```

**Sources:** [src/Buffer.h:596-623](), [src/runtime/HalideBuffer.h:2196-2410]()

### Dirty Tracking

The buffer maintains two dirty flags:

| Flag | Meaning | Set By | Clear By |
|------|---------|--------|----------|
| `host_dirty()` | Host has newer data | Modifying host buffer | `copy_to_device()` |
| `device_dirty()` | Device has newer data | Device computation | `copy_to_host()` |

**Manual control:**

```cpp
buf.set_host_dirty(true);     // Indicate host modification
buf.set_device_dirty(false);  // Clear device dirty flag
buf.device_sync();            // Synchronize if dirty
```

**Sources:** [src/runtime/HalideBuffer.h:2078-2157]()

### Device Cropping

When cropping a buffer with device allocation, the runtime creates a device crop that shares the underlying allocation:

```cpp
Buffer<float> full(1024, 1024);
full.device_malloc(DeviceAPI::CUDA);

// Creates device crop that shares allocation
Buffer<float> window = full.cropped(0, 256, 512);
```

The crop maintains a reference to the original buffer via `DevRefCountCropped`, preventing premature deallocation.

**Sources:** [src/runtime/HalideBuffer.h:305-323](), [src/runtime/HalideBuffer.h:521-567]()

---

## Advanced Features

### Custom Memory Layout

**Storage order specification:**

```cpp
// Interleaved layout: channels innermost
Buffer<uint8_t> interleaved({640, 480, 3}, {2, 0, 1});
assert(interleaved.dim(2).stride() == 1);

// Planar layout: channels outermost  
Buffer<uint8_t> planar(640, 480, 3);
assert(planar.dim(0).stride() == 1);
```

**Sources:** [test/correctness/halide_buffer.cpp:492-532]()

### Copy Operations

**Deep copy:**

```cpp
Buffer<float> original(100, 80, 3);
Buffer<float> duplicate = original.copy();  // Independent copy

// Copy with type conversion
Buffer<int> int_copy = original.copy();  // Error: type mismatch
Buffer<> void_buf = original.copy();     // OK: copies to Buffer<void>
```

**Copy between buffers:**

```cpp
Buffer<float> src(100, 80, 3);
Buffer<float> dst(100, 80, 3);

dst.copy_from(src);  // Copies matching regions

// Partial copy
Buffer<float> src_window = src.cropped({{0, 20, 60}, {1, 10, 40}});
dst.copy_from(src_window);  // Only copies cropped region
```

**Layout conversion:**

```cpp
Buffer<float> planar(100, 80, 3);
Buffer<float> interleaved = planar.copy_to_interleaved();  // Channels innermost
Buffer<float> back_to_planar = interleaved.copy_to_planar();  // Channels outermost
```

**Sources:** [src/runtime/HalideBuffer.h:2473-2748](), [test/correctness/halide_buffer.cpp:48-104]()

### Metadata Access

**Buffer properties:**

```cpp
size_t total_elements = buf.number_of_elements();
size_t bytes = buf.size_in_bytes();
int dims = buf.dimensions();
Type elem_type = buf.type();

// Check ownership
bool owns_host = buf.owns_host_memory();
bool has_device = buf.has_device_allocation();
```

**Raw buffer access:**

```cpp
halide_buffer_t *raw = buf.raw_buffer();  // Pointer to C structure
```

**Sources:** [src/runtime/HalideBuffer.h:651-686](), [src/Buffer.h:384-393]()

### Named Buffers (Halide::Buffer)

The `Halide::Buffer` wrapper adds naming for debugging:

```cpp
Buffer<float> a(100, 80, "input_image");
Buffer<float> b(100, 80, "output_image");

std::string name = a.name();  // "input_image"
b.set_name("processed");
```

Names appear in error messages and can be useful for debugging pipelines.

**Sources:** [src/Buffer.h:360-369](), [src/Buffer.h:18-24]()

---

## Integration with Halide Pipelines

### Buffer as Input/Output

```mermaid
graph LR
    subgraph "Pipeline Definition"
        Func["Func f"]
    end
    
    subgraph "Input Buffers"
        InBuf["Buffer&lt;uint8_t&gt; input"]
    end
    
    subgraph "Realization"
        Realize["f.realize(output)"]
    end
    
    subgraph "Output Buffers"
        OutBuf["Buffer&lt;float&gt; output"]
    end
    
    InBuf -->|"f(x,y) = input(x,y)"| Func
    Func --> Realize
    Realize --> OutBuf
    
    style InBuf fill:#e1f5ff
    style OutBuf fill:#ffe1e1
```

**Usage pattern:**

```cpp
// Define input
Buffer<uint8_t> input(640, 480, 3);

// Use in Func
Func brightness;
brightness(x, y, c) = input(x, y, c) * 1.2f;

// Realize to output
Buffer<float> output(640, 480, 3);
brightness.realize(output);
```

**Sources:** [src/Buffer.h:579-594]()

### Type Safety

The buffer type system prevents common errors:

```cpp
Buffer<float> float_buf(100, 100);
Buffer<int> int_buf(100, 100);

// Compile error: type mismatch
// Buffer<int> wrong = float_buf;

// Runtime error: dimension mismatch  
Buffer<float, 3> three_d(10, 10, 10);
// Buffer<float, 2> wrong = three_d;  // Compile error with static dims
Buffer<float> dyn = three_d;  // OK: converts to dynamic
Buffer<float, 2> two_d = dyn; // Runtime check fails
```

**Sources:** [src/Buffer.h:129-154](), [test/correctness/halide_buffer.cpp:146-165]()

---

**Page Sources:**
- [src/runtime/HalideBuffer.h:1-2748]()
- [src/Buffer.h:1-628]()
- [src/Type.h:1-579]()
- [test/correctness/halide_buffer.cpp:1-553]()
- [src/CPlusPlusMangle.cpp:1-783]()

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [python_bindings/src/halide/halide_/PyEnums.cpp](python_bindings/src/halide/halide_/PyEnums.cpp)
- [src/AllocationBoundsInference.cpp](src/AllocationBoundsInference.cpp)
- [src/Bounds.cpp](src/Bounds.cpp)
- [src/Bounds.h](src/Bounds.h)
- [src/BoundsInference.cpp](src/BoundsInference.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Func.cpp](src/Func.cpp)
- [src/Func.h](src/Func.h)
- [src/Function.cpp](src/Function.cpp)
- [src/Function.h](src/Function.h)
- [src/LLVM_Runtime_Linker.cpp](src/LLVM_Runtime_Linker.cpp)
- [src/Lower.cpp](src/Lower.cpp)
- [src/Pipeline.cpp](src/Pipeline.cpp)
- [src/Pipeline.h](src/Pipeline.h)
- [src/Schedule.cpp](src/Schedule.cpp)
- [src/Schedule.h](src/Schedule.h)
- [src/ScheduleFunctions.cpp](src/ScheduleFunctions.cpp)
- [src/StorageFlattening.cpp](src/StorageFlattening.cpp)
- [src/Target.cpp](src/Target.cpp)
- [src/Target.h](src/Target.h)
- [src/WrapCalls.cpp](src/WrapCalls.cpp)
- [src/WrapCalls.h](src/WrapCalls.h)
- [src/runtime/HalideRuntime.h](src/runtime/HalideRuntime.h)
- [test/correctness/bounds_query_respects_specialize_fail.cpp](test/correctness/bounds_query_respects_specialize_fail.cpp)

</details>



## Purpose and Scope

The Compilation Pipeline describes the sequence of transformations that convert user-defined `Func` objects into executable machine code or other output formats. This page covers the overall compilation flow from high-level API calls through intermediate representations to final code generation.

For details on specific subsystems:
- For the lowering passes and IR transformations, see [Lowering Pipeline Overview](#4.1)
- For bounds inference specifics, see [Bounds and Allocation Inference](#4.2)
- For loop nest construction, see [Loop Nest Construction](#4.3)
- For JIT execution mechanics, see [JIT Compilation System](#8.1)
- For code generation backends, see [Code Generation](#6)

## Compilation Flow Overview

The Halide compilation pipeline transforms a high-level functional description into optimized machine code through several distinct phases:

```mermaid
graph TD
    User["User Code: Func definitions"] --> Entry{Entry Point}
    Entry -->|JIT| JIT["Pipeline::compile_jit"]
    Entry -->|AOT| AOT["Pipeline::compile_to_*"]
    
    JIT --> Lower["lower() function"]
    AOT --> Lower
    
    Lower --> DeepCopy["deep_copy: clone Func graph"]
    DeepCopy --> Schedule["schedule_functions:<br/>build loop nests"]
    Schedule --> Bounds["bounds_inference:<br/>compute regions"]
    Bounds --> Allocate["allocation_bounds_inference:<br/>size allocations"]
    Allocate --> Flatten["storage_flattening:<br/>linearize indexing"]
    Flatten --> Optimize["IR optimization passes"]
    Optimize --> Module["Module with LoweredFunc"]
    
    Module --> CodeGen{Code Generation}
    CodeGen -->|LLVM| LLVMIR["LLVM IR"]
    CodeGen -->|C++| CppSource["C++ Source"]
    CodeGen -->|GPU| ShaderCode["GPU Kernel Code"]
    
    LLVMIR --> JITComp["JIT: LLVM ORC"]
    LLVMIR --> AOTComp["AOT: LLVM Backend"]
    CppSource --> Files["Source Files"]
    ShaderCode --> Runtime["GPU Runtime"]
    
    JITComp --> Execute["Execute"]
    AOTComp --> Library["Static Library"]
    Files --> Compile["Compile Separately"]
    Runtime --> Execute
    
    Library --> Link["Link with Application"]
    Compile --> Link
```

**Sources:** [src/Lower.cpp:1-500](), [src/Pipeline.cpp:1-200](), [src/Func.cpp:1-100]()

## Entry Points and API

### Func to Pipeline

Users define computations using `Func` objects, which are combined into a `Pipeline` for compilation:

```mermaid
graph LR
    subgraph "User API Layer"
        F1["Func f1"]
        F2["Func f2"]
        F3["Func output"]
    end
    
    subgraph "Internal Representation"
        Func1["Function (f1.func)"]
        Func2["Function (f2.func)"]
        Func3["Function (output.func)"]
    end
    
    subgraph "Pipeline"
        PC["PipelineContents"]
        Outputs["vector&lt;Function&gt; outputs"]
        JIT["JITCache jit_cache"]
        Mod["Module module"]
    end
    
    F1 --> Func1
    F2 --> Func2
    F3 --> Func3
    
    Func3 --> PC
    PC --> Outputs
    PC --> JIT
    PC --> Mod
    
    Outputs --> Compile["compile_jit() or<br/>compile_to_*()"]
```

**Entry Point Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `Pipeline::compile_jit` | [src/Pipeline.cpp:500-600]() | JIT compilation with LLVM ORC |
| `Pipeline::compile_to_module` | [src/Pipeline.cpp:800-900]() | Generate Module for AOT |
| `Pipeline::compile_to_static_library` | [src/Pipeline.cpp:900-1000]() | Generate static library |
| `Pipeline::compile_to_file` | [src/Pipeline.cpp:700-800]() | Generate files (object, header, etc.) |
| `Func::realize` | [src/Func.cpp:2000-2100]() | Convenience: JIT compile and execute |

**Sources:** [src/Pipeline.cpp:100-200](), [src/Pipeline.h:1-100](), [src/Func.cpp:65-90]()

### Compilation Modes

```mermaid
graph TB
    subgraph "JIT Mode"
        JIT1["Target with JIT feature"]
        JIT2["compile_jit()"]
        JIT3["LLVM ORC JIT"]
        JIT4["JITModule in memory"]
        JIT5["Direct function call"]
        
        JIT1 --> JIT2 --> JIT3 --> JIT4 --> JIT5
    end
    
    subgraph "AOT Mode"
        AOT1["Target without JIT"]
        AOT2["compile_to_module()"]
        AOT3["Module::compile()"]
        AOT4["OutputFileType selection"]
        AOT5["Files on disk"]
        
        AOT1 --> AOT2 --> AOT3 --> AOT4 --> AOT5
    end
    
    subgraph "Output Types"
        OBJ["object: .o/.obj"]
        LIB["static_library: .a/.lib"]
        HDR["c_header: .h"]
        SRC["c_source: .cpp"]
        ASM["assembly: .s"]
        BC["bitcode: .bc"]
        
        AOT4 --> OBJ
        AOT4 --> LIB
        AOT4 --> HDR
        AOT4 --> SRC
        AOT4 --> ASM
        AOT4 --> BC
    end
```

**Sources:** [src/Pipeline.cpp:400-800](), [src/Module.cpp:1-200]()

## The Lower Function

The `lower()` function is the central dispatcher that coordinates all compilation phases. It is called by both JIT and AOT paths.

### Lower Implementation Structure

```mermaid
graph TD
    Entry["lower(outputs, name, target)"] --> Validate["Validate arguments"]
    Validate --> DeepCopy["deep_copy(output_funcs)"]
    
    DeepCopy --> TQ["lower_target_query_ops"]
    TQ --> Strict["strictify_float"]
    Strict --> Root["Set outputs to compute_root"]
    Root --> Lock["Lock loop levels"]
    
    Lock --> Wrap["wrap_func_calls"]
    Wrap --> Order["realization_order"]
    Order --> Simp["simplify_specializations"]
    
    Simp --> LowerImpl["lower_impl(...)"]
    
    subgraph "lower_impl phases"
        LI1["schedule_functions"]
        LI2["inject_memoization"]
        LI3["bounds_inference"]
        LI4["sliding_window"]
        LI5["uniquify_variable_names"]
        LI6["allocation_bounds_inference"]
        LI7["storage_folding"]
        LI8["storage_flattening"]
        LI9["50+ more passes..."]
    end
    
    LowerImpl --> LI1 --> LI2 --> LI3 --> LI4 --> LI5 --> LI6 --> LI7 --> LI8 --> LI9
    
    LI9 --> Module["Module with LoweredFunc"]
```

**Key Lower Phases:**

| Phase | Function | Purpose |
|-------|----------|---------|
| Deep Copy | `deep_copy` | Clone Function graph to avoid mutations |
| Realization Order | `realization_order` | Topological sort of dependencies |
| Schedule Functions | `schedule_functions` | Build initial loop nests from schedules |
| Bounds Inference | `bounds_inference` | Compute required/provided regions |
| Storage Flattening | `storage_flattening` | Convert multi-dim to linear indexing |
| Simplification | `simplify` | Constant folding and algebraic simplification |
| Vectorization | `VectorizeLoops` | SIMD code generation |

**Sources:** [src/Lower.cpp:137-500](), [src/Lower.h:1-50]()

## Data Flow Through Compilation

### Key Data Structures

```mermaid
graph LR
    subgraph "Frontend"
        Func["Func"]
        Function["Function<br/>(Internal)"]
        Definition["Definition<br/>(pure + updates)"]
        Schedule["StageSchedule"]
    end
    
    subgraph "IR"
        Stmt["Stmt tree"]
        Expr["Expr nodes"]
        For["For loops"]
        Provide["Provide nodes"]
    end
    
    subgraph "Module"
        Module["Module"]
        LoweredFunc["LoweredFunc"]
        Buffer["Buffer<>"]
        Argument["Argument"]
    end
    
    subgraph "Backend"
        LLVM["llvm::Module"]
        AST["C++ AST"]
        PTX["PTX text"]
    end
    
    Func --> Function
    Function --> Definition
    Definition --> Schedule
    
    Schedule --> Stmt
    Stmt --> For
    Stmt --> Provide
    For --> Expr
    Provide --> Expr
    
    Stmt --> Module
    Module --> LoweredFunc
    LoweredFunc --> Buffer
    LoweredFunc --> Argument
    
    Module --> LLVM
    Module --> AST
    Module --> PTX
```

**Sources:** [src/Function.h:30-100](), [src/IR.h:1-200](), [src/Module.h:1-100]()

### Intermediate Representations

**Function → Stmt Transformation:**

The compilation process transforms high-level `Function` objects into low-level `Stmt` (statement) trees:

1. **Function**: Contains pure definition and update definitions, each with scheduling directives
2. **Definition**: Specifies the RHS expressions and LHS arguments 
3. **Stmt**: Tree of IR nodes representing imperative code (For loops, LetStmt, Provide, etc.)

```mermaid
graph TB
    subgraph "Function Representation"
        F["Function 'f'"]
        Init["init_def (pure)"]
        U1["updates[0]"]
        U2["updates[1]"]
        Sched["FuncSchedule"]
        
        F --> Init
        F --> U1
        F --> U2
        F --> Sched
    end
    
    subgraph "Stmt Representation"
        Realize["Realize 'f'"]
        ProducerConsumer["ProducerConsumer"]
        ForX["For x"]
        ForY["For y"]
        Prov["Provide f(x,y)"]
        
        Realize --> ProducerConsumer
        ProducerConsumer --> ForX
        ForX --> ForY
        ForY --> Prov
    end
    
    Init -.schedule_functions.-> Realize
    Sched -.build_loop_nest.-> ForX
```

**Sources:** [src/ScheduleFunctions.cpp:1-200](), [src/IR.h:100-500](), [src/Function.h:1-100]()

## Lowering Pass Categories

The `lower_impl` function in [src/Lower.cpp:137-430]() applies over 50 transformation passes, organized into logical phases:

### Pass Organization

```mermaid
graph TD
    Start["Initial Stmt"] --> P1["Phase 1:<br/>Loop Nest Construction"]
    
    P1 --> schedule_functions
    schedule_functions --> inject_memoization
    inject_memoization --> inject_tracing
    inject_tracing --> add_parameter_checks
    
    add_parameter_checks --> P2["Phase 2:<br/>Bounds Analysis"]
    
    P2 --> bounds_inference
    bounds_inference --> add_split_factor_checks
    add_split_factor_checks --> remove_extern_loops
    remove_extern_loops --> sliding_window
    sliding_window --> uniquify_variable_names
    
    uniquify_variable_names --> P3["Phase 3:<br/>Memory Planning"]
    
    P3 --> allocation_bounds_inference
    allocation_bounds_inference --> add_image_checks
    add_image_checks --> storage_folding
    storage_folding --> inject_prefetch
    inject_prefetch --> skip_stages
    skip_stages --> fork_async_producers
    fork_async_producers --> split_tuples
    
    split_tuples --> P4["Phase 4:<br/>Storage & Indexing"]
    
    P4 --> bound_small_allocations
    bound_small_allocations --> storage_flattening
    storage_flattening --> add_atomic_mutex
    add_atomic_mutex --> unpack_buffers
    
    unpack_buffers --> P5["Phase 5:<br/>Device Code"]
    
    P5 --> select_gpu_api
    select_gpu_api --> inject_host_dev_buffer_copies
    inject_host_dev_buffer_copies --> inject_hexagon_rpc
    inject_hexagon_rpc --> fuse_gpu_thread_loops
    
    fuse_gpu_thread_loops --> P6["Phase 6:<br/>Optimization"]
    
    P6 --> simplify
    simplify --> unroll_loops
    unroll_loops --> vectorize_loops
    vectorize_loops --> find_intrinsics
    find_intrinsics --> optimize_shuffles
    
    optimize_shuffles --> End["Final Stmt"]
```

**Sources:** [src/Lower.cpp:137-430]()

### Critical Passes Summary

| Pass | File | Purpose |
|------|------|---------|
| `schedule_functions` | [src/ScheduleFunctions.cpp:1-100]() | Build loop nests from scheduling directives |
| `bounds_inference` | [src/BoundsInference.cpp:1-100]() | Compute boxes_required and boxes_provided |
| `allocation_bounds_inference` | [src/AllocationBoundsInference.cpp:1-50]() | Determine allocation sizes |
| `storage_flattening` | [src/StorageFlattening.cpp:1-100]() | Linearize multi-dimensional buffers |
| `storage_folding` | [src/StorageFolding.cpp:1-50]() | Reuse allocations via sliding windows |
| `vectorize_loops` | [src/VectorizeLoops.cpp:1-100]() | Generate SIMD code |
| `inject_host_dev_buffer_copies` | [src/InjectHostDevBufferCopies.cpp:1-50]() | Insert GPU memory transfers |
| `simplify` | [src/Simplify.cpp:1-100]() | Algebraic simplification and constant folding |

**Sources:** [src/Lower.cpp:180-400]()

## Module Generation and Output

After lowering produces a `Stmt`, it is packaged into a `Module` object containing one or more `LoweredFunc` objects.

### Module Structure

```mermaid
graph TB
    Module["Module"]
    
    Module --> Name["name: string"]
    Module --> Target["target: Target"]
    Module --> Funcs["functions:<br/>vector&lt;LoweredFunc&gt;"]
    Module --> Buffers["buffers:<br/>vector&lt;Buffer&lt;&gt;&gt;"]
    Module --> SubModules["submodules:<br/>vector&lt;Module&gt;"]
    
    Funcs --> LF1["LoweredFunc 'main'"]
    Funcs --> LF2["LoweredFunc 'extern1'"]
    
    LF1 --> Args["args:<br/>vector&lt;Argument&gt;"]
    LF1 --> Body["body: Stmt"]
    LF1 --> LType["linkage: LinkageType"]
    LF1 --> NM["name_mangling:<br/>NameMangling"]
    
    SubModules --> GPU["GPU device code"]
    SubModules --> HEX["Hexagon DSP code"]
```

**Sources:** [src/Module.h:1-200](), [src/Module.cpp:1-100]()

### Output Compilation

The `Module::compile()` method dispatches to appropriate backends:

```mermaid
graph TD
    MC["Module::compile(outputs)"] --> Check["Check OutputFileType"]
    
    Check -->|LLVM-based| LLVM["compile_llvm()"]
    Check -->|C++ source| Cpp["compile_cpp()"]
    Check -->|standalone| Runtime["compile_standalone_runtime()"]
    
    subgraph "LLVM Path"
        LLVM --> CGLlvm["CodeGen_LLVM::compile"]
        CGLlvm --> Target{Target}
        Target -->|x86/ARM/etc| Native["Native code"]
        Target -->|PTX| PTX["CodeGen_PTX_Dev"]
        Target -->|Wasm| Wasm["CodeGen_WebAssembly"]
        
        Native --> LLVMOut["LLVM output"]
        PTX --> LLVMOut
        Wasm --> LLVMOut
        
        LLVMOut --> Format{Format}
        Format -->|object| OBJ[".o/.obj file"]
        Format -->|static_library| AR["Archive .a/.lib"]
        Format -->|assembly| ASM[".s/.asm file"]
        Format -->|bitcode| BC[".bc file"]
        Format -->|llvm_assembly| LL[".ll file"]
    end
    
    subgraph "C++ Path"
        Cpp --> CodeGenC["CodeGen_C::compile"]
        CodeGenC --> CppFile[".cpp source file"]
        CodeGenC --> HFile[".h header file"]
    end
    
    subgraph "Runtime Path"
        Runtime --> ExtractRT["Extract runtime from Module"]
        ExtractRT --> RTLib["halide_runtime.a"]
    end
```

**OutputFileType enum values:**

| Type | Extension | Backend |
|------|-----------|---------|
| `object` | `.o` / `.obj` | LLVM → object file |
| `static_library` | `.a` / `.lib` | LLVM → archive |
| `c_header` | `.h` | C++ source generator |
| `c_source` | `.cpp` | C++ source generator |
| `assembly` | `.s` / `.asm` | LLVM → text assembly |
| `bitcode` | `.bc` | LLVM → bitcode |
| `llvm_assembly` | `.ll` | LLVM → text IR |
| `stmt` | `.stmt` | Pretty-print IR |
| `schedule` | `.schedule.h` | Schedule description |

**Sources:** [src/Module.cpp:200-800](), [src/LLVM_Output.cpp:1-200](), [src/CodeGen_C.cpp:1-100]()

## Compilation Arguments and Inference

The compilation pipeline automatically infers arguments (inputs and outputs) from the Function definitions if not explicitly specified.

### Argument Inference Flow

```mermaid
graph LR
    Funcs["Function definitions"] --> InferArgs["infer_arguments()"]
    
    InferArgs --> FindCalls["find_transitive_calls()"]
    FindCalls --> ExtImgs["External ImageParams"]
    FindCalls --> ExtParams["External Params"]
    FindCalls --> ExtBuffers["External Buffers"]
    
    ExtImgs --> Args["vector&lt;Argument&gt;"]
    ExtParams --> Args
    ExtBuffers --> Args
    
    Outputs["Output Functions"] --> OutArgs["Output buffer args"]
    OutArgs --> Args
    
    Args --> Sort["Sort by name"]
    Sort --> Final["Final argument list"]
```

**Argument Types:**

| Argument::Kind | Description | Example |
|----------------|-------------|---------|
| `InputScalar` | Scalar parameter | `Param<int> size` |
| `InputBuffer` | Input image/buffer | `ImageParam input(Float(32), 2)` |
| `OutputBuffer` | Output buffer | Output Func |

**Sources:** [src/InferArguments.cpp:1-200](), [src/Argument.h:1-100](), [src/Pipeline.cpp:200-400]()

## JIT vs AOT Compilation

### Comparison Table

| Aspect | JIT | AOT |
|--------|-----|-----|
| **Trigger** | `realize()`, `compile_jit()` | `compile_to_*()` |
| **Target** | Must include `JIT` feature | Must NOT include `JIT` feature |
| **Output** | `JITModule` in memory | Files on disk |
| **LLVM** | LLVM ORC JIT (LLJIT) | LLVM static compiler |
| **Linking** | Dynamic at runtime | Static at link time |
| **Runtime** | `JITSharedRuntime` | Linked halide_runtime.a |
| **Execution** | Immediate via function pointer | Via linked executable |
| **Caching** | `JITCache` in PipelineContents | No caching |

**JIT Execution Path:**

```mermaid
graph TD
    Realize["buffer.realize()"] --> CheckCache["Check JITCache"]
    CheckCache -->|Miss| Lower["lower()"]
    CheckCache -->|Hit| Execute
    
    Lower --> Module["Module"]
    Module --> CompJIT["compile_jit()"]
    CompJIT --> JITMod["JITModule::compile_module()"]
    JITMod --> LLJIT["LLVM LLJIT::addIRModule()"]
    LLJIT --> Symbol["Lookup main symbol"]
    Symbol --> Cache["Store in JITCache"]
    Cache --> Execute["Call function pointer"]
```

**AOT Execution Path:**

```mermaid
graph TD
    CompTo["compile_to_static_library()"] --> Lower["lower()"]
    Lower --> Module["Module"]
    Module --> Compile["Module::compile()"]
    Compile --> LLVM["LLVM static compilation"]
    LLVM --> Archive["Create .a/.lib archive"]
    Archive --> Disk["Write to disk"]
    
    Disk -.Later.-> AppLink["Application links library"]
    AppLink --> AppCode["Application calls generated function"]
    AppCode --> RuntimeLink["Calls halide_runtime.a"]
    RuntimeLink --> Exec["Execute"]
```

**Sources:** [src/Pipeline.cpp:400-800](), [src/JITModule.cpp:1-300](), [src/Module.cpp:500-800]()

## Target Configuration

The `Target` object specifies the compilation target and features:

### Target Components

```mermaid
graph TB
    Target["Target"]
    
    Target --> OS["OS: Linux/Windows/OSX/<br/>Android/IOS/WebAssembly"]
    Target --> Arch["Arch: X86/ARM/Hexagon/<br/>WebAssembly/RISCV"]
    Target --> Bits["Bits: 32 or 64"]
    Target --> Features["Features:<br/>bitset of capabilities"]
    
    Features --> CPU["CPU: SSE41/AVX/AVX2/<br/>NEON/SVE/HVX"]
    Features --> GPU["GPU: CUDA/OpenCL/<br/>Metal/Vulkan"]
    Features --> Mode["Mode: JIT/Debug/<br/>NoAsserts"]
```

**Common Target Strings:**

| Target String | Meaning |
|---------------|---------|
| `host` | Auto-detect host capabilities |
| `x86-64-linux` | 64-bit x86 Linux, auto features |
| `x86-64-linux-sse41` | 64-bit x86 Linux with SSE4.1 |
| `arm-64-android` | 64-bit ARM Android |
| `host-cuda` | Host with CUDA GPU support |
| `wasm-32-wasmrt` | 32-bit WebAssembly |

**Sources:** [src/Target.h:1-200](), [src/Target.cpp:1-500]()

## Summary

The Halide compilation pipeline transforms functional definitions into efficient machine code through a multi-stage process:

1. **Frontend Processing**: `Func` → `Function` → dependency graph
2. **Lowering**: 50+ IR transformation passes via `lower_impl()`
3. **Module Creation**: Package as `Module` with `LoweredFunc` objects
4. **Backend Code Generation**: LLVM, C++, or GPU shader code
5. **Output**: JIT executable or AOT files (object, library, source)

The pipeline is designed to be flexible, supporting multiple targets, compilation modes, and output formats while maintaining a consistent internal representation based on statement and expression trees.

**Sources:** [src/Lower.cpp:1-500](), [src/Pipeline.cpp:1-1000](), [src/Module.cpp:1-800]()

---

# Page: Lowering Pipeline Overview

# Lowering Pipeline Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [python_bindings/src/halide/halide_/PyEnums.cpp](python_bindings/src/halide/halide_/PyEnums.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/LLVM_Runtime_Linker.cpp](src/LLVM_Runtime_Linker.cpp)
- [src/Lower.cpp](src/Lower.cpp)
- [src/Target.cpp](src/Target.cpp)
- [src/Target.h](src/Target.h)
- [src/runtime/HalideRuntime.h](src/runtime/HalideRuntime.h)

</details>



## Purpose and Scope

This document describes the lowering pipeline in Halide—the critical phase that transforms scheduled IR into optimized code ready for backend code generation. The pipeline is implemented primarily in the `lower_impl` function and consists of 50+ sequential IR transformation passes that progressively refine and optimize the IR.

For information about how the input to lowering is generated from user-defined schedules, see [Loop Nest Construction](#4.3). For details on specific optimization subcategories, see [Bounds and Allocation Inference](#4.2) and [Storage Optimization](#4.4). For information about what happens after lowering, see [Code Generation](#6).

## Overview

The lowering pipeline transforms high-level, scheduled Halide IR into low-level, optimized IR suitable for code generation. It takes:

- **Input**: Scheduled function definitions (from `schedule_functions`)
- **Configuration**: Target architecture, optimization flags, custom passes
- **Output**: Optimized IR statements, device code, argument metadata, buffer allocations

The pipeline is deterministic and applies transformations in a carefully orchestrated sequence, where the output of each pass becomes the input to the next. The order is critical—many passes depend on invariants established by earlier passes.

**Sources**: [src/Lower.cpp:137-586]()

## The `lower_impl` Function

```mermaid
graph TB
    subgraph "lower_impl Entry Point"
        A["lower_impl()<br/>[Lower.cpp:137]"]
        B["Input:<br/>output_funcs<br/>pipeline_name<br/>Target<br/>args"]
        C["Output:<br/>Module<br/>with LoweredFunc"]
    end
    
    A --> B
    A --> C
    
    subgraph "Key Components"
        D["deep_copy()"]
        E["LoweringLogger"]
        F["Pass Sequence"]
        G["Custom Passes"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    
    style A fill:#f9f9f9
    style F fill:#f9f9f9
```

**Diagram 1**: Entry point structure for the lowering pipeline

The `lower_impl` function at [src/Lower.cpp:137-586]() is the main orchestrator. It begins by creating a deep copy of the entire function graph to avoid mutating the original definitions. The `LoweringLogger` class ([src/Lower.cpp:94-135]()) optionally tracks timing and IR changes between passes for debugging.

**Sources**: [src/Lower.cpp:137-586](), [src/Lower.cpp:94-135]()

## Pass Categories and Phases

The 50+ lowering passes are organized into logical phases. Each phase groups related transformations that work together to achieve specific optimization goals:

```mermaid
graph TB
    subgraph "Phase 1: Setup & Loop Building"
        P1A["deep_copy<br/>wrap_func_calls<br/>realization_order"]
        P1B["schedule_functions"]
        P1C["inject_memoization<br/>inject_tracing<br/>add_parameter_checks"]
    end
    
    subgraph "Phase 2: Bounds Analysis"
        P2A["compute_function_value_bounds"]
        P2B["clamp_unsafe_accesses"]
        P2C["bounds_inference"]
        P2D["allocation_bounds_inference"]
        P2E["add_image_checks"]
    end
    
    subgraph "Phase 3: Storage Management"
        P3A["storage_folding"]
        P3B["storage_flattening"]
        P3C["unpack_buffers"]
        P3D["add_atomic_mutex"]
    end
    
    subgraph "Phase 4: Loop Optimization"
        P4A["unroll_loops"]
        P4B["vectorize_loops"]
        P4C["partition_loops"]
        P4D["trim_no_ops"]
    end
    
    subgraph "Phase 5: Device Offload"
        P5A["canonicalize_gpu_vars"]
        P5B["select_gpu_api"]
        P5C["inject_host_dev_buffer_copies"]
        P5D["inject_hexagon_rpc<br/>inject_gpu_offload"]
    end
    
    subgraph "Phase 6: Final Optimization"
        P6A["common_subexpression_elimination"]
        P6B["find_intrinsics"]
        P6C["remove_dead_allocations"]
        P6D["strip_asserts"]
    end
    
    P1A --> P1B --> P1C
    P1C --> P2A --> P2B --> P2C --> P2D --> P2E
    P2E --> P3A --> P3B --> P3C --> P3D
    P3D --> P4A --> P4B --> P4C --> P4D
    P4D --> P5A --> P5B --> P5C --> P5D
    P5D --> P6A --> P6B --> P6C --> P6D
```

**Diagram 2**: High-level pass organization by phase

**Sources**: [src/Lower.cpp:137-586]()

## Complete Pass Sequence

The following table documents all major passes in execution order, their purpose, and their location in the codebase:

| # | Pass Name | Purpose | Source File |
|---|-----------|---------|-------------|
| 1 | `deep_copy` | Clone function graph to avoid mutations | Lower.cpp:151 |
| 2 | `lower_target_query_ops` | Replace target query expressions | Lower.cpp:153, TargetQueryOps.cpp |
| 3 | `strictify_float` | Apply strict float semantics if needed | Lower.cpp:155, StrictifyFloat.cpp |
| 4 | `schedule_functions` | Build initial loop nests from schedules | Lower.cpp:183, ScheduleFunctions.cpp |
| 5 | `inject_memoization` | Add memoization infrastructure (if used) | Lower.cpp:188, Memoization.cpp |
| 6 | `inject_tracing` | Add tracing calls for debugging | Lower.cpp:194, Tracing.cpp |
| 7 | `add_parameter_checks` | Validate parameter constraints | Lower.cpp:198, AddParameterChecks.cpp |
| 8 | `compute_function_value_bounds` | Analyze min/max values for all functions | Lower.cpp:204, Bounds.cpp |
| 9 | `clamp_unsafe_accesses` | Protect data-dependent memory accesses | Lower.cpp:209, ClampUnsafeAccesses.cpp |
| 10 | `bounds_inference` | Infer computation regions required | Lower.cpp:216, BoundsInference.cpp |
| 11 | `add_split_factor_checks` | Assert split factors are positive | Lower.cpp:220, AddSplitFactorChecks.cpp |
| 12 | `remove_extern_loops` | Remove placeholder loops for extern stages | Lower.cpp:224, RemoveExternLoops.cpp |
| 13 | `sliding_window` | Optimize buffer allocation for sliding access | Lower.cpp:228, SlidingWindow.cpp |
| 14 | `uniquify_variable_names` | Ensure all variables have unique names | Lower.cpp:235, UniquifyVariableNames.cpp |
| 15 | `simplify` | Algebraic simplification and constant folding | Lower.cpp:239, Simplify.cpp |
| 16 | `simplify_correlated_differences` | Simplify index arithmetic patterns | Lower.cpp:243, SimplifyCorrelatedDifferences.cpp |
| 17 | `allocation_bounds_inference` | Determine allocation sizes | Lower.cpp:247, AllocationBoundsInference.cpp |
| 18 | `add_image_checks` | Add buffer bounds and constraints checks | Lower.cpp:256, AddImageChecks.cpp |
| 19 | `remove_undef` | Remove code dependent on undefined values | Lower.cpp:260, RemoveUndef.cpp |
| 20 | `storage_folding` | Reuse allocations to reduce memory | Lower.cpp:264, StorageFolding.cpp |
| 21 | `debug_to_file` | Inject debug_to_file calls | Lower.cpp:268, DebugToFile.cpp |
| 22 | `inject_prefetch` | Add prefetch directives | Lower.cpp:272, Prefetch.cpp |
| 23 | `lower_safe_promises` | Remove safe promise guards | Lower.cpp:276, UnsafePromises.cpp |
| 24 | `skip_stages` | Add conditional skipping of stages | Lower.cpp:280, SkipStages.cpp |
| 25 | `fork_async_producers` | Add async producer infrastructure | Lower.cpp:284, AsyncProducers.cpp |
| 26 | `split_tuples` | Destructure tuple-valued realizations | Lower.cpp:288, SplitTuples.cpp |
| 27 | `canonicalize_gpu_vars` | Standardize GPU variable names | Lower.cpp:293, CanonicalizeGPUVars.cpp |
| 28 | `bound_small_allocations` | Promote small allocations to constants | Lower.cpp:299, BoundSmallAllocations.cpp |
| 29 | `storage_flattening` | Convert multi-dim to linear indexing | Lower.cpp:303, StorageFlattening.cpp |
| 30 | `add_atomic_mutex` | Allocate mutexes for atomic operations | Lower.cpp:307, AddAtomicMutex.cpp |
| 31 | `unpack_buffers` | Unpack buffer structs into scalar args | Lower.cpp:311, UnpackBuffers.cpp |
| 32 | `rewrite_memoized_allocations` | Adjust allocations for memoization (if used) | Lower.cpp:316, Memoization.cpp |
| 33 | `select_gpu_api` | Choose GPU API for GPU loops | Lower.cpp:324, SelectGPUAPI.cpp |
| 34 | `inject_host_dev_buffer_copies` | Add host↔device memory transfers | Lower.cpp:328, InjectHostDevBufferCopies.cpp |
| 35 | `simplify` + `unify_duplicate_lets` | Second simplification pass | Lower.cpp:341-342, Simplify.cpp |
| 36 | `reduce_prefetch_dimension` | Reduce prefetch dimensionality | Lower.cpp:346, Prefetch.cpp |
| 37 | `simplify_correlated_differences` | Index simplification (second pass) | Lower.cpp:350, SimplifyCorrelatedDifferences.cpp |
| 38 | `bound_constant_extent_loops` | Bound loops with constant extents | Lower.cpp:354, BoundConstantExtentLoops.cpp |
| 39 | `unroll_loops` | Unroll loops marked for unrolling | Lower.cpp:358, UnrollLoops.cpp |
| 40 | `vectorize_loops` | Convert scalar loops to vector operations | Lower.cpp:362, VectorizeLoops.cpp |
| 41 | `fuse_gpu_thread_loops` | Synchronize GPU threads per block | Lower.cpp:369, FuseGPUThreadLoops.cpp |
| 42 | `rewrite_interleavings` | Detect and optimize vector interleaving | Lower.cpp:374, Deinterleave.cpp |
| 43 | `partition_loops` | Split loops to simplify boundary conditions | Lower.cpp:379, PartitionLoops.cpp |
| 44 | `stage_strided_loads` | Optimize strided memory accesses | Lower.cpp:384, StageStridedLoads.cpp |
| 45 | `trim_no_ops` | Remove loops that do nothing | Lower.cpp:388, TrimNoOps.cpp |
| 46 | `rebase_loops_to_zero` | Rebase loop mins to zero | Lower.cpp:392, RebaseLoopsToZero.cpp |
| 47 | `hoist_loop_invariant_if_statements` | Move conditionals outside loops | Lower.cpp:397, LICM.cpp |
| 48 | `inject_early_frees` | Free memory as soon as possible | Lower.cpp:401, EarlyFree.cpp |
| 49 | `fuzz_float_stores` | Inject noise into float stores (if enabled) | Lower.cpp:406, FuzzFloatStores.cpp |
| 50 | `inject_profiling` | Add profiling instrumentation (if enabled) | Lower.cpp:420, Profiling.cpp |
| 51 | `lower_warp_shuffles` | Lower warp shuffle operations (CUDA) | Lower.cpp:426, LowerWarpShuffles.cpp |
| 52 | `common_subexpression_elimination` | Eliminate redundant expressions | Lower.cpp:431, CSE.cpp |
| 53 | `lower_unsafe_promises` | Convert promise nodes | Lower.cpp:434, UnsafePromises.cpp |
| 54 | `extract_tile_operations` | Extract tile operations (AVX512) | Lower.cpp:439, ExtractTileOperations.cpp |
| 55 | `flatten_nested_ramps` | Flatten nested ramp expressions | Lower.cpp:444, FlattenNestedRamps.cpp |
| 56 | `remove_dead_allocations` | Remove unused allocations | Lower.cpp:448, RemoveDeadAllocations.cpp |
| 57 | `hoist_loop_invariant_values` | Move invariant expressions out of loops | Lower.cpp:450, LICM.cpp |
| 58 | `find_intrinsics` | Match patterns to target intrinsics | Lower.cpp:457, FindIntrinsics.cpp |
| 59 | `hoist_prefetches` | Move prefetches to optimal locations | Lower.cpp:461, Prefetch.cpp |
| 60 | `strip_asserts` | Remove assertions (if NoAsserts enabled) | Lower.cpp:466, StripAsserts.cpp |
| 61 | Custom passes | User-defined IR transformations | Lower.cpp:474-479 |
| 62 | `inject_hexagon_rpc` | Generate Hexagon offload code | Lower.cpp:487, HexagonOffload.cpp |
| 63 | `inject_gpu_offload` | Generate GPU kernel code | Lower.cpp:496, OffloadGPULoops.cpp |
| 64 | `infer_arguments` | Determine function arguments | Lower.cpp:510, InferArguments.cpp |
| 65 | `lower_parallel_tasks` | Lower parallel constructs to task system | Lower.cpp:514, LowerParallelTasks.cpp |

**Sources**: [src/Lower.cpp:137-586]()

## Key Pass Dependencies

Understanding dependencies between passes is critical for maintaining the pipeline:

```mermaid
graph TB
    subgraph "Critical Dependencies"
        A["schedule_functions"]
        B["bounds_inference"]
        C["allocation_bounds_inference"]
        D["uniquify_variable_names"]
        E["storage_flattening"]
        F["vectorize_loops"]
        G["find_intrinsics"]
        H["simplify"]
    end
    
    A -->|"Requires"| B
    B -->|"Requires"| C
    C -->|"Requires"| E
    D -->|"Enables"| H
    E -->|"Requires"| F
    H -->|"Must precede"| G
    
    subgraph "Simplification Points"
        S1["simplify (first)"]
        S2["simplify (second)"]
        S3["simplify (after vectorize)"]
    end
    
    D --> S1
    C --> S1
    S1 --> C
    E --> S2
    F --> S3
```

**Diagram 3**: Critical pass dependencies

Several passes have important constraints:

- **`uniquify_variable_names`** ([src/Lower.cpp:235]()) must run before most simplification is safe, as it ensures syntactic equivalence implies semantic equivalence
- **`bounds_inference`** ([src/Lower.cpp:216]()) injects nested variable definitions, requiring special handling until `uniquify_variable_names` cleans them up
- **`simplify`** ([src/Lower.cpp:239]()) runs multiple times throughout the pipeline at strategic points
- **`find_intrinsics`** ([src/Lower.cpp:457]()) must run after the final simplification, as it creates patterns the simplifier would undo
- **`storage_flattening`** ([src/Lower.cpp:303]()) must precede `vectorize_loops` as vectorization assumes linear memory layout

**Sources**: [src/Lower.cpp:232-241](), [src/Lower.cpp:213-218](), [src/Lower.cpp:454-458]()

## Logging and Debugging

The `LoweringLogger` class provides debugging capabilities:

```cpp
class LoweringLogger {
    Stmt last_written;
    std::chrono::time_point<std::chrono::high_resolution_clock> last_time;
    std::vector<std::pair<double, std::string>> timings;
    bool time_lowering_passes = false;
```

Enable timing with the `HL_TIME_LOWERING_PASSES` environment variable. The logger tracks:
- IR changes between passes (debug level 2)
- Execution time for each pass
- Aggregate timing statistics

**Sources**: [src/Lower.cpp:94-135]()

## Target-Specific Paths

Different target architectures enable different pass subsets:

```mermaid
graph TB
    subgraph "CPU Path"
        CPU1["Standard passes"]
        CPU2["vectorize_loops"]
        CPU3["find_intrinsics"]
    end
    
    subgraph "GPU Path"
        GPU1["canonicalize_gpu_vars"]
        GPU2["select_gpu_api"]
        GPU3["fuse_gpu_thread_loops"]
        GPU4["inject_host_dev_buffer_copies"]
        GPU5["inject_gpu_offload"]
    end
    
    subgraph "Hexagon Path"
        HEX1["Standard passes"]
        HEX2["inject_hexagon_rpc"]
        HEX3["inject_host_dev_buffer_copies"]
    end
    
    subgraph "Conditional Passes"
        COND1["inject_memoization<br/>(if any_memoized)"]
        COND2["inject_profiling<br/>(if Profile/ProfileByTimer)"]
        COND3["fuzz_float_stores<br/>(if FuzzFloatStores)"]
        COND4["lower_warp_shuffles<br/>(if CUDA)"]
        COND5["extract_tile_operations<br/>(if AVX512_SapphireRapids)"]
        COND6["strip_asserts<br/>(if NoAsserts)"]
    end
    
    CPU1 --> CPU2 --> CPU3
    GPU1 --> GPU2 --> GPU3 --> GPU4 --> GPU5
    HEX1 --> HEX2 --> HEX3
```

**Diagram 4**: Target-specific pass paths

The `will_inject_host_copies` flag ([src/Lower.cpp:250-253]()) determines whether device-specific passes execute:
```cpp
bool will_inject_host_copies =
    (t.has_gpu_feature() ||
     t.has_feature(Target::HexagonDma) ||
     (t.arch != Target::Hexagon && (t.has_feature(Target::HVX))));
```

**Sources**: [src/Lower.cpp:250-253](), [src/Lower.cpp:291-501]()

## Custom Pass Integration

Users can inject custom passes at the end of the standard pipeline:

```cpp
if (!custom_passes.empty()) {
    for (size_t i = 0; i < custom_passes.size(); i++) {
        debug(1) << "Running custom lowering pass " << i << "...\n";
        s = custom_passes[i]->mutate(s);
        debug(1) << "Lowering after custom pass " << i << ":\n"
                 << s << "\n\n";
    }
}
```

Custom passes receive the IR after all standard optimizations but before device offloading. They must implement the `IRMutator` interface.

**Sources**: [src/Lower.cpp:473-480]()

## Output and Post-Processing

After all passes complete, `lower_impl`:

1. Stores a conceptual copy of the IR ([src/Lower.cpp:483]())
2. Performs device offloading (Hexagon, GPU) ([src/Lower.cpp:485-501]())
3. Infers final argument list ([src/Lower.cpp:510]())
4. Lowers parallel tasks to closures ([src/Lower.cpp:514-527]())
5. Wraps everything in a `LoweredFunc` ([src/Lower.cpp:583-595]())
6. Populates the output `Module` ([src/Lower.cpp:604-621]())

The resulting `Module` contains:
- Main function implementation
- Device kernel implementations (if GPU/Hexagon)
- Closure implementations (if parallel tasks)
- Embedded buffers (if any)
- Target information and metadata

**Sources**: [src/Lower.cpp:483-621]()

## Summary

The lowering pipeline is the core of Halide's compilation strategy. Its 50+ passes transform high-level scheduled IR through multiple optimization stages:

1. **Setup**: Build loop nests, inject tracing/memoization
2. **Bounds**: Infer memory access regions and allocation sizes
3. **Storage**: Optimize memory layout and allocation
4. **Loops**: Unroll, vectorize, and partition loops
5. **Device**: Offload to GPU/Hexagon with appropriate synchronization
6. **Final**: Eliminate dead code, match intrinsics, clean up

Each pass assumes specific invariants about the IR structure and must maintain invariants for subsequent passes. The ordering is carefully designed to maximize optimization opportunities while maintaining correctness.

**Sources**: [src/Lower.cpp:1-686](), [src/Lower.h:1-39]()

---

# Page: Bounds and Allocation Inference

# Bounds and Allocation Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AllocationBoundsInference.cpp](src/AllocationBoundsInference.cpp)
- [src/Bounds.cpp](src/Bounds.cpp)
- [src/Bounds.h](src/Bounds.h)
- [src/BoundsInference.cpp](src/BoundsInference.cpp)
- [src/Func.cpp](src/Func.cpp)
- [src/Func.h](src/Func.h)
- [src/Function.cpp](src/Function.cpp)
- [src/Function.h](src/Function.h)
- [src/Pipeline.cpp](src/Pipeline.cpp)
- [src/Pipeline.h](src/Pipeline.h)
- [src/Schedule.cpp](src/Schedule.cpp)
- [src/Schedule.h](src/Schedule.h)
- [src/ScheduleFunctions.cpp](src/ScheduleFunctions.cpp)
- [src/StorageFlattening.cpp](src/StorageFlattening.cpp)
- [src/WrapCalls.cpp](src/WrapCalls.cpp)
- [src/WrapCalls.h](src/WrapCalls.h)
- [test/correctness/bounds_query_respects_specialize_fail.cpp](test/correctness/bounds_query_respects_specialize_fail.cpp)

</details>



## Purpose and Scope

This system determines the memory access patterns and buffer allocation sizes needed for Halide pipelines during compilation. It consists of two primary passes in the lowering pipeline:

1. **BoundsInference**: Analyzes function definitions to determine what memory regions each stage reads (`boxes_required`) and writes (`boxes_touched`), injecting bounds variables (`.min`, `.max`, `.extent`) into the IR.

2. **AllocationBoundsInference**: Computes the actual buffer sizes needed for intermediate allocations by analyzing the regions touched throughout the computation.

These passes enable Halide to:
- Automatically compute buffer sizes for intermediate results
- Determine input region requirements for each stage
- Validate that buffer accesses are within bounds
- Enable storage optimizations like sliding windows and folding

For information about how bounds are used during loop construction, see [Loop Nest Construction](#4.3). For storage layout optimizations that use these bounds, see [Storage Optimization](#4.4).

---

## System Architecture

The bounds and allocation inference system operates in two distinct phases during lowering:

```mermaid
graph TB
    Pipeline["Pipeline::compile_to_module()"] --> Lower["lower()"]
    Lower --> BI["BoundsInference Pass"]
    Lower --> ABI["AllocationBoundsInference Pass"]
    
    subgraph "BoundsInference Pass"
        BI --> BoxReq["boxes_required()"]
        BI --> BoxTouch["boxes_touched()"]
        BI --> InjectBounds["Inject .min/.max/.extent vars"]
    end
    
    subgraph "AllocationBoundsInference Pass"
        ABI --> BoxTouched["box_touched() for each Realize"]
        ABI --> ComputeExtent["Compute extent_realized"]
        ABI --> InjectAlloc["Inject min_realized/max_realized"]
    end
    
    BoxReq --> BoundsScope["bounds_of_expr_in_scope()"]
    BoxTouch --> BoundsScope
    BoxTouched --> BoundsScope
    
    InjectBounds --> IR1["IR with bounds vars"]
    InjectAlloc --> IR2["IR with allocation bounds"]
    
    IR1 --> Schedule["ScheduleFunctions"]
    IR2 --> Storage["StorageFlattening"]
```

**Diagram: Bounds and Allocation Inference in the Lowering Pipeline**

Sources: [src/BoundsInference.cpp:1-2700](), [src/AllocationBoundsInference.cpp:1-150](), [src/Bounds.cpp:1-2800]()

---

## Key Data Structures

### Interval

Represents a one-dimensional range with minimum and maximum bounds:

| Field | Type | Purpose |
|-------|------|---------|
| `min` | `Expr` | Lower bound (inclusive) |
| `max` | `Expr` | Upper bound (inclusive) |

Special values: `Interval::pos_inf()` and `Interval::neg_inf()` represent unbounded ranges.

**Defined in:** [src/Interval.h]()

### Box

Represents an N-dimensional rectangular region:

| Field | Type | Purpose |
|-------|------|---------|
| `used` | `Expr` | Condition under which this region is accessed |
| `bounds` | `std::vector<Interval>` | Per-dimension bounds |

**Example:** For `f(x, y)` where `0 <= x < 10` and `5 <= y < 15`:
```
Box {
  used = const_true(),
  bounds = [
    Interval(0, 9),    // x dimension
    Interval(5, 14)    // y dimension
  ]
}
```

**Defined in:** [src/Bounds.h:53-91]()

### FuncValueBounds

Maps function outputs to their value ranges:

```cpp
typedef std::map<std::pair<std::string, int>, Interval> FuncValueBounds;
```

The key is `(function_name, value_index)` where `value_index` selects which output of a tuple-valued function.

**Defined in:** [src/Bounds.h:17]()

Sources: [src/Bounds.h:1-119](), [src/Bounds.cpp:105-108]()

---

## Bounds Computation

### Core Algorithm: bounds_of_expr_in_scope

This function computes the minimum and maximum possible values of an expression given variable bounds:

```mermaid
graph TB
    Expr["Input Expression"] --> Visitor["Bounds IRVisitor"]
    Scope["Scope<Interval>"] --> Visitor
    FuncBounds["FuncValueBounds"] --> Visitor
    
    Visitor --> IntImm["IntImm: single point"]
    Visitor --> Var["Variable: lookup in scope"]
    Visitor --> Add["Add: combine intervals"]
    Visitor --> Mul["Mul: cross product"]
    Visitor --> Min["Min: interval of mins"]
    Visitor --> Max["Max: interval of maxes"]
    Visitor --> Call["Call: use func_bounds"]
    Visitor --> Select["Select: union of branches"]
    
    IntImm --> Result["Interval result"]
    Var --> Result
    Add --> Result
    Mul --> Result
    Min --> Result
    Max --> Result
    Call --> Result
    Select --> Result
```

**Diagram: Expression Bounds Computation Flow**

The `Bounds` visitor class [src/Bounds.cpp:159-1470]() traverses the expression tree and computes intervals for each node:

- **Constants**: Return single-point intervals
- **Variables**: Look up in the scope or use type bounds
- **Arithmetic ops**: Combine operand intervals (e.g., `[a,b] + [c,d] = [a+c, b+d]`)
- **Comparisons**: Return boolean intervals based on provable relationships
- **Calls**: Use `FuncValueBounds` or return type bounds
- **Select**: Compute union of true and false branches

**Special handling for overflow:** For types that can overflow (int8, int16, uint8, uint16), the implementation checks if operations would overflow and falls back to type bounds if so.

Sources: [src/Bounds.cpp:159-1470]()

### Finding Constant Bounds

For optimization purposes, it's often useful to find constant bounds:

```cpp
Expr find_constant_bound(const Expr &e, Direction d, const Scope<Interval> &scope)
```

This attempts to find a constant upper or lower bound by:
1. Simplifying the expression with `bound_correlated_differences()`
2. Computing the interval with `bounds_of_expr_in_scope()`
3. Returning only if the min/max is a compile-time constant

Sources: [src/Bounds.cpp:110-136]()

---

## Memory Region Analysis

### boxes_required vs boxes_touched

These are the two fundamental region analysis operations:

```mermaid
graph LR
    subgraph "boxes_required"
        BRStmt["Statement/Expr"] --> BRAnalyze["Analyze Calls"]
        BRAnalyze --> BRResult["Map: func_name -> Box<br/>What regions this code READS"]
    end
    
    subgraph "boxes_touched"
        BTStmt["Statement"] --> BTAnalyze["Analyze Provides"]
        BTAnalyze --> BTResult["Map: func_name -> Box<br/>What regions this code WRITES"]
    end
    
    BRResult --> Fusion["Used together for<br/>producer-consumer analysis"]
    BTResult --> Fusion
```

**Diagram: Region Analysis Functions**

| Function | Purpose | Tracks |
|----------|---------|--------|
| `boxes_required` | Analyzes reads | `Call` nodes |
| `boxes_touched` | Analyzes writes | `Provide` nodes |
| `boxes_provided` | Same as `boxes_touched` | Alias for consistency |

**Implementation details:**

1. **boxes_required** [src/Bounds.cpp:1545-1808]():
   - Traverses expressions looking for `Call` nodes
   - For each call, computes the box of accessed coordinates
   - Handles conditionals by computing union of branches
   - Respects control flow (if statements, assertions)

2. **boxes_touched** [src/Bounds.cpp:1810-2052]():
   - Traverses statements looking for `Provide` nodes
   - Computes the box of stored coordinates
   - Handles predicates on the provide statement

**Example:**
```cpp
// For: f(x, y) = g(x-1, y) + g(x+1, y)
boxes_required(stmt) = {
  "g": Box { bounds = [Interval(x-1, x+1), Interval(y, y)] }
}
boxes_touched(stmt) = {
  "f": Box { bounds = [Interval(x, x), Interval(y, y)] }
}
```

Sources: [src/Bounds.cpp:1473-2052](), [src/Bounds.h:108-119]()

---

## BoundsInference Pass

This pass analyzes the entire pipeline to determine what regions each stage needs from its producers, then injects bound variables into the IR.

### Algorithm Overview

```mermaid
graph TB
    Start["BoundsInference::mutate()"] --> BuildStages["Build Stage DAG"]
    BuildStages --> TopoSort["Topological sort stages"]
    
    TopoSort --> InitBounds["Initialize output bounds"]
    InitBounds --> PropLoop["For each stage in reverse order"]
    
    PropLoop --> GetConsumerBounds["Get bounds required by consumers"]
    GetConsumerBounds --> ComputeRequired["boxes_required() for stage body"]
    ComputeRequired --> PropToProducers["Propagate to producer stages"]
    PropToProducers --> PropLoop
    
    PropLoop --> InjectVars["Inject .min/.max/.extent variables"]
    InjectVars --> WrapProducer["Wrap ProducerConsumer nodes"]
    WrapProducer --> Result["IR with bounds"]
```

**Diagram: BoundsInference Pass Algorithm**

### Stage Structure

Each stage in the pipeline is represented internally:

```mermaid
classDiagram
    class Stage {
        +Function func
        +size_t stage
        +string name
        +vector~int~ consumers
        +map bounds
        +vector~CondValue~ exprs
        +set~ReductionVariable~ rvars
        +Inliner* inliner
    }
    
    class CondValue {
        +Expr cond
        +Expr value
    }
    
    Stage --> CondValue : contains
```

**Diagram: Stage Data Structure**

A `Stage` [src/BoundsInference.cpp:262-592]() represents either:
- The pure definition (stage 0)
- An update definition (stage > 0)

Key fields:
- `consumers`: Indices of stages that consume this stage's output
- `bounds`: For each consumer, what region they require (as a `Box`)
- `exprs`: Left-hand-side arguments and right-hand-side values, with specialization conditions
- `rvars`: All reduction variables used in this stage

### Bounds Propagation

The pass works backward through the pipeline:

1. **Initialize output bounds** [src/BoundsInference.cpp:2300-2350]():
   - For pipeline outputs, bounds come from the realization request
   - Example: `realize(f, {0, 10, 0, 20})` sets `f`'s bounds to `[0,9]×[0,19]`

2. **Propagate backward** [src/BoundsInference.cpp:2350-2600]():
   - For each stage, compute `boxes_required()` for its body
   - This determines what regions it needs from its producers
   - Store these in each producer's `bounds` map

3. **Inject variables** [src/BoundsInference.cpp:2000-2200]():
   - For each dimension of each function, inject:
     - `func.dim.min`: Minimum coordinate required
     - `func.dim.max`: Maximum coordinate required  
     - `func.dim.extent`: Size of the region (`max - min + 1`)

### Handling Specializations

Functions can have multiple specialized definitions with different bounds requirements. The pass handles this by:

1. Computing bounds for each specialization separately
2. Using `CondValue` to represent conditional expressions
3. Taking the union of all specialization bounds when needed

**Example:**
```cpp
f(x) = x;
f(x).specialize(param > 10) = x * 2;

// BoundsInference computes:
// - Bounds for default case
// - Bounds for specialized case  
// - Union of both for producer requirements
```

Sources: [src/BoundsInference.cpp:238-2700](), [src/Func.cpp:762-856]()

---

## AllocationBoundsInference Pass

After `BoundsInference` determines what regions are needed, `AllocationBoundsInference` computes the actual buffer sizes for `Realize` nodes.

### Algorithm

```mermaid
graph TB
    Realize["Visit Realize node"] --> BoxTouched["box_touched(body, name)"]
    BoxTouched --> CheckEmpty["b.empty()?"]
    
    CheckEmpty -->|Yes| Drop["Drop Realize node"]
    CheckEmpty -->|No| GetBounds["Get Function bounds"]
    
    GetBounds --> CheckBound["Bound specified?"]
    CheckBound -->|Yes| UseBound["Use bound.extent"]
    CheckBound -->|No| UseBox["Use b[i].min to b[i].max"]
    
    UseBound --> CheckModulus["Modulus specified?"]
    UseBox --> CheckModulus
    
    CheckModulus -->|Yes| RoundUp["Round extent to modulus"]
    CheckModulus -->|No| UseExtent["Use computed extent"]
    
    RoundUp --> Inject["Inject .min_realized/.max_realized/.extent_realized"]
    UseExtent --> Inject
    
    Inject --> Result["LetStmt wrappers around Realize"]
```

**Diagram: AllocationBoundsInference Algorithm**

### Computing Realized Bounds

For each `Realize` node, the pass:

1. **Computes box_touched** [src/AllocationBoundsInference.cpp:44]():
   ```cpp
   Box b = box_touched(op->body, op->name, empty_scope, func_bounds);
   ```
   This determines what region of the buffer is actually written to.

2. **Applies user constraints** [src/AllocationBoundsInference.cpp:58-104]():
   - `bound.min`: Override the minimum coordinate
   - `bound.extent`: Override the extent (may be larger than required)
   - `bound.modulus`/`bound.remainder`: Round extent to a multiple

3. **Generates variables** [src/AllocationBoundsInference.cpp:66-104]():
   - `func.dim.min_realized`: Actual min coordinate allocated
   - `func.dim.max_realized`: Actual max coordinate allocated
   - `func.dim.extent_realized`: Actual buffer size

### Example Transformation

**Before:**
```cpp
realize f(x, y) in [0, 10] × [0, 20]:
  produce f:
    f(x, y) = ...
```

**After AllocationBoundsInference:**
```cpp
let f.x.min_realized = 0
let f.x.max_realized = 9
let f.x.extent_realized = 10
let f.y.min_realized = 0
let f.y.max_realized = 19
let f.y.extent_realized = 20
realize f(x, y) in [0, 10] × [0, 20]:
  produce f:
    f(x, y) = ...
```

### Handling Storage Bounds

Users can specify explicit storage bounds via `Func::bound()`:

| Constraint | Effect | Code Location |
|------------|--------|---------------|
| `f.bound(x, min, extent)` | Sets minimum and size | [src/AllocationBoundsInference.cpp:77-84]() |
| `f.bound(x, Expr(), extent)` | Sets only size | [src/AllocationBoundsInference.cpp:82-87]() |
| `f.align_bounds(x, modulus, remainder)` | Rounds extent to alignment | [src/AllocationBoundsInference.cpp:89-103]() |

The pass validates that explicit bounds are large enough and generates assertions if needed [src/AllocationBoundsInference.cpp:154-160]().

Sources: [src/AllocationBoundsInference.cpp:1-150]()

---

## Integration in the Lowering Pipeline

The bounds inference passes are part of the larger lowering pipeline:

```mermaid
graph TB
    Input["User Pipeline"] --> Lower["Lower::lower()"]
    
    Lower --> Inline["inline_wrappers()"]
    Inline --> Schedule["schedule_functions()"]
    Schedule --> BoundsPass["bounds_inference()"]
    BoundsPass --> AllocPass["allocation_bounds_inference()"]
    AllocPass --> Sliding["sliding_window()"]
    Sliding --> Storage["storage_flattening()"]
    
    subgraph "Bounds Inference Phase"
        BoundsPass
        AllocPass
    end
    
    Storage --> Later["Further lowering passes..."]
```

**Diagram: Position in Lowering Pipeline**

### Sequence of Operations

1. **Before BoundsInference** [src/Lower.cpp:200-300]():
   - Functions are scheduled (loop nests built)
   - Compute_at relationships established
   - But no bounds information exists yet

2. **BoundsInference** [src/Lower.cpp:~350]():
   - Analyzes memory access patterns
   - Injects `.min/.max/.extent` variables
   - Establishes producer-consumer relationships

3. **AllocationBoundsInference** [src/Lower.cpp:~380]():
   - Computes buffer sizes for allocations
   - Injects `.min_realized/.max_realized/.extent_realized`
   - Validates explicit bounds

4. **After bounds inference** [src/Lower.cpp:400+]():
   - `sliding_window()` can optimize ring buffers
   - `storage_flattening()` converts multidimensional indices to linear
   - Later passes can rely on bounds being computed

### Bounds Variables in IR

After these passes, the IR contains these variable categories:

| Variable Pattern | Meaning | Injected By |
|-----------------|---------|-------------|
| `func.dim.min` | Min coordinate required by consumers | BoundsInference |
| `func.dim.max` | Max coordinate required by consumers | BoundsInference |
| `func.dim.extent` | Size required by consumers | BoundsInference |
| `func.dim.min_realized` | Min coordinate actually allocated | AllocationBoundsInference |
| `func.dim.max_realized` | Max coordinate actually allocated | AllocationBoundsInference |
| `func.dim.extent_realized` | Size actually allocated | AllocationBoundsInference |

These variables are used by:
- Loop bound computation [src/ScheduleFunctions.cpp:428-467]()
- Storage flattening [src/StorageFlattening.cpp:54-107]()
- Sliding window optimization
- Device code generation

Sources: [src/Lower.cpp:200-500](), [src/BoundsInference.cpp:2600-2700](), [src/AllocationBoundsInference.cpp:1-150]()

---

## Advanced Topics

### Fused Loop Handling

When stages are fused with `compute_with()`, bounds inference must handle shared loop nests:

1. **Detect fusion** [src/BoundsInference.cpp:134-190]():
   - `is_fused_with_others()` checks if stages share loop levels
   - Uses `fused_groups` and `fused_pairs_in_groups` data structures

2. **Coordinate bounds** [src/BoundsInference.cpp:2400-2500]():
   - Fused stages must have compatible bounds
   - The system computes a common bound that covers all fused stages

### Reduction Domain Bounds

Reduction variables have special handling:

1. **RVar bounds** [src/BoundsInference.cpp:458-464]():
   - Stored in `stage.rvars` set
   - Used to determine what variables are pure vs reduction

2. **Split reductions** [src/Bounds.cpp:696-758]():
   - When an RVar is split, bounds propagate through the split
   - The system tracks bounds through `apply_split()` transformations

### Inline and Root Cases

Special handling for boundary cases:

```mermaid
graph LR
    Stage --> CheckInline{"Inlined?"}
    CheckInline -->|Yes| InlineBody["Inline into consumer<br/>No separate bounds"]
    CheckInline -->|No| CheckRoot{"compute_root()?"}
    
    CheckRoot -->|Yes| RootBounds["Bounds from output request"]
    CheckRoot -->|No| ComputeAt["Bounds from compute_at location"]
    
    InlineBody --> Result["Bounds handling"]
    RootBounds --> Result
    ComputeAt --> Result
```

**Diagram: Special Bound Cases**

- **Inlined functions**: No separate bounds; expressions substituted directly
- **compute_root()**: Bounds come from the pipeline output request
- **compute_at()**: Bounds determined by the parent stage's bounds

Sources: [src/BoundsInference.cpp:1900-2100](), [src/BoundsInference.cpp:194-236]()

---

## Key Implementation Files

| File | Primary Responsibility | Key Classes/Functions |
|------|----------------------|----------------------|
| [src/BoundsInference.cpp]() | Main bounds inference pass | `BoundsInference`, `boxes_required`, `boxes_touched` |
| [src/AllocationBoundsInference.cpp]() | Allocation size computation | `AllocationInference`, `box_touched` |
| [src/Bounds.cpp]() | Core bounds computation | `Bounds` visitor, `bounds_of_expr_in_scope` |
| [src/Bounds.h]() | Data structures and interface | `Interval`, `Box`, `FuncValueBounds` |
| [src/ScheduleFunctions.cpp]() | Uses bounds for loop construction | `build_loop_nest`, bound variable usage |
| [src/StorageFlattening.cpp]() | Uses bounds for memory layout | `flatten_args` with `.min/.stride` vars |

---

# Page: Loop Nest Construction

# Loop Nest Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AllocationBoundsInference.cpp](src/AllocationBoundsInference.cpp)
- [src/Bounds.cpp](src/Bounds.cpp)
- [src/Bounds.h](src/Bounds.h)
- [src/BoundsInference.cpp](src/BoundsInference.cpp)
- [src/Func.cpp](src/Func.cpp)
- [src/Func.h](src/Func.h)
- [src/Function.cpp](src/Function.cpp)
- [src/Function.h](src/Function.h)
- [src/Pipeline.cpp](src/Pipeline.cpp)
- [src/Pipeline.h](src/Pipeline.h)
- [src/Schedule.cpp](src/Schedule.cpp)
- [src/Schedule.h](src/Schedule.h)
- [src/ScheduleFunctions.cpp](src/ScheduleFunctions.cpp)
- [src/StorageFlattening.cpp](src/StorageFlattening.cpp)
- [src/WrapCalls.cpp](src/WrapCalls.cpp)
- [src/WrapCalls.h](src/WrapCalls.h)
- [test/correctness/bounds_query_respects_specialize_fail.cpp](test/correctness/bounds_query_respects_specialize_fail.cpp)

</details>



## Purpose and Scope

Loop Nest Construction is a critical lowering pass in Halide that transforms user-specified scheduling directives into concrete IR loop nests. This pass, implemented primarily in the `ScheduleFunctions` module, takes the abstract schedule (splits, fuses, reorders, compute_at/store_at directives) and builds the actual `For`, `LetStmt`, and `IfThenElse` nodes that implement the computation.

This page focuses on how loop nests are constructed from scheduling directives. For information about how loop bounds are inferred, see [Bounds and Allocation Inference](#4.2). For storage layout transformations that happen after loop nest construction, see [Storage Optimization](#4.4).

**Sources:** [src/ScheduleFunctions.cpp:1-50]()

---

## Overview of the Schedule-to-IR Transformation

The loop nest construction process converts a high-level schedule into low-level IR through several steps:

```mermaid
graph TD
    USERSCHED["User Schedule Directives<br/>split(), fuse(), reorder()<br/>compute_at(), store_at()"]
    STAGESCHEDULE["StageSchedule Object<br/>dims: vector&lt;Dim&gt;<br/>splits: vector&lt;Split&gt;"]
    APPLYSPLIT["apply_split()<br/>Generate LetStmts and predicates<br/>for each split"]
    BUILDNEST["build_loop_nest()<br/>Construct For loops<br/>from dims"]
    PROVIDE["Provide Node<br/>(computation body)"]
    IR["Final IR<br/>For/LetStmt/IfThenElse"]
    
    USERSCHED --> STAGESCHEDULE
    STAGESCHEDULE --> APPLYSPLIT
    APPLYSPLIT --> BUILDNEST
    PROVIDE --> BUILDNEST
    BUILDNEST --> IR
```

The transformation happens in these phases:
1. **Schedule Collection**: User calls like `f.split(x, xo, xi, 4)` populate the `StageSchedule` with `Split` and `Dim` records
2. **Split Application**: Each `Split` generates `LetStmt` nodes and predicates via `apply_split()`
3. **Nest Construction**: The `dims` list determines loop order, creating `For` nodes from innermost to outermost
4. **Predicate Ordering**: Predicates and let statements are reordered for optimal bounds inference

**Sources:** [src/ScheduleFunctions.cpp:184-467](), [src/Func.cpp:482-548]()

---

## Key Data Structures

### The Dim Structure

Each dimension in a stage's loop nest is represented by a `Dim` object:

| Field | Type | Purpose |
|-------|------|---------|
| `var` | `std::string` | Variable name for this dimension |
| `for_type` | `ForType` | Serial, Parallel, Vectorized, Unrolled, GPUBlock, GPUThread, etc. |
| `device_api` | `DeviceAPI` | Which device API (Host, CUDA, OpenCL, etc.) |
| `partition_policy` | `Partition` | Loop partitioning strategy |
| `dim_type` | `DimType` | PureVar, PureRVar, ImpureRVar |

The `dims` vector in a `StageSchedule` represents the loop nest from **innermost to outermost**. For example, after `f(x, y)` with `split(x, xo, xi, 4)`, the dims might be `[xi, xo, y]` (innermost first).

**Sources:** [src/Schedule.h:350-400](), [src/ScheduleFunctions.cpp:279-282]()

### The Split Structure

Each split/fuse/rename operation is recorded as a `Split` object:

| Field | Type | Purpose |
|-------|------|---------|
| `old_var` | `std::string` | Variable being split/fused |
| `outer` | `std::string` | Outer variable name (for split) or first var (for fuse) |
| `inner` | `std::string` | Inner variable name (for split) or second var (for fuse) |
| `factor` | `Expr` | Split factor |
| `exact` | `bool` | Whether factor exactly divides extent |
| `tail` | `TailStrategy` | How to handle tail cases |
| `split_type` | `SplitType` | SplitVar, FuseVars, RenameVar, or Purify |

**Sources:** [src/Schedule.h:240-300](), [src/ApplySplit.h:1-50]()

### The Container Structure

During loop nest construction, an internal `Container` structure tracks the nesting context:

```mermaid
graph LR
    Container["Container"]
    For["For Loop<br/>type=Container::For<br/>dim_idx, name"]
    Let["Let Statement<br/>type=Container::Let<br/>name, value"]
    If["If Predicate<br/>type=Container::If<br/>condition"]
    IfInner["Inner If<br/>type=Container::IfInner<br/>fused loop guard"]
    
    Container --> For
    Container --> Let
    Container --> If
    Container --> IfInner
```

**Sources:** [src/ScheduleFunctions.cpp:47-65]()

---

## Loop Nest Building Process

### Main Entry Point: build_loop_nest

The `build_loop_nest()` function [src/ScheduleFunctions.cpp:184-467]() is the core algorithm:

```mermaid
graph TD
    START["Start with Provide body"]
    SPLITS["Process splits in order<br/>apply_split() for each"]
    SUBSTITUTE["Substitute split definitions<br/>into body via graph_substitute()"]
    CSE["Common subexpression<br/>elimination"]
    CONTAINERS["Extract LetStmts and Ifs<br/>into Container vector"]
    DIMS["Create For containers<br/>for each dim in dims list"]
    REORDER["Reorder containers<br/>for bounds inference"]
    WRAP["Wrap body in containers<br/>from innermost to outermost"]
    BOUNDS["Add loop bound LetStmts<br/>.loop_min and .loop_max"]
    
    START --> SPLITS
    SPLITS --> SUBSTITUTE
    SUBSTITUTE --> CSE
    CSE --> CONTAINERS
    CONTAINERS --> DIMS
    DIMS --> REORDER
    REORDER --> WRAP
    WRAP --> BOUNDS
```

**Algorithm Steps:**

1. **Split Application** [src/ScheduleFunctions.cpp:228-264](): For each split in the schedule, call `apply_split()` to generate:
   - `LetStmt` nodes defining new variables
   - Predicate expressions for tail handling
   - Substitution rules for variable renaming

2. **Substitution** [src/ScheduleFunctions.cpp:238-263](): Replace old variable references with split definitions:
   - `Substitution`: Replace everywhere
   - `SubstitutionInCalls`: Replace only in Call nodes
   - `SubstitutionInProvides`: Replace only in Provide args

3. **Container Extraction** [src/ScheduleFunctions.cpp:285-298](): Strip LetStmts and IfThenElse nodes into a `Container` vector

4. **Loop Creation** [src/ScheduleFunctions.cpp:279-282](): Add `For` containers for each dimension in `dims` (outermost to innermost in the vector)

5. **Reordering** [src/ScheduleFunctions.cpp:332-407](): Move containers outward when safe:
   - Pure `LetStmt` nodes move as far out as dependencies allow
   - Predicates move out to tighten bounds inference
   - Fused loop guards stay inside For loops

6. **Rewrapping** [src/ScheduleFunctions.cpp:410-424](): Reconstruct IR by wrapping body in containers (reverse order)

7. **Bound Definition** [src/ScheduleFunctions.cpp:428-464](): Add LetStmts defining `.loop_min` and `.loop_max` for each dimension

**Sources:** [src/ScheduleFunctions.cpp:184-467]()

---

## Split Application Details

### The apply_split Function

The `apply_split()` function [src/ApplySplit.cpp:1-300]() converts a `Split` record into IR transformations. It returns a vector of `ApplySplitResult` objects, each representing an IR transformation:

```mermaid
graph TD
    SPLIT["Split Record<br/>old_var='x'<br/>outer='xo', inner='xi'<br/>factor=4"]
    
    COMPUTE["Compute new variable<br/>definitions"]
    
    LET1["LetStmt<br/>xo = x / 4"]
    LET2["LetStmt<br/>xi = x % 4"]
    PRED["Predicate<br/>(tail handling)"]
    SUBST["Substitution<br/>x -> xo*4 + xi"]
    
    SPLIT --> COMPUTE
    COMPUTE --> LET1
    COMPUTE --> LET2
    COMPUTE --> PRED
    COMPUTE --> SUBST
```

### ApplySplitResult Types

| Type | Purpose | Example |
|------|---------|---------|
| `LetStmt` | Define a new variable | `let xo = x / 4` |
| `Substitution` | Replace old var everywhere | `x` → `xo*4 + xi` |
| `SubstitutionInCalls` | Replace only in Call nodes | For predicates |
| `SubstitutionInProvides` | Replace only in Provide args | For scatters |
| `Predicate` | Add if-then-else guard | `if (likely(xi < x.loop_max))` |
| `PredicateCalls` | Predicate function calls | Wrap calls in `if_then_else` |
| `PredicateProvides` | Predicate stores | Add to Provide predicate |
| `BlendProvides` | Read-modify-write for tail | `select(cond, new_val, old_val)` |

**Sources:** [src/ApplySplit.h:1-100](), [src/ApplySplit.cpp:1-300]()

### Tail Strategy Implementation

Different `TailStrategy` values generate different predicates:

| Strategy | Implementation | Use Case |
|----------|---------------|----------|
| `RoundUp` | Extend loop bounds | Fast, but may over-compute |
| `GuardWithIf` | `if (likely(x < extent))` around body | Safe, adds epilogue |
| `Predicate` | Add to Provide predicate field | GPU-friendly |
| `PredicateLoads` | Predicate only loads | Innermost splits |
| `PredicateStores` | Predicate only stores | Innermost splits |
| `ShiftInwards` | Adjust iteration bounds | For pure definitions |
| `ShiftInwardsAndBlend` | Read-modify-write | For updates, no races |
| `RoundUpAndBlend` | Like RoundUp + blend | Vectorized updates |

**Sources:** [src/Schedule.h:32-133](), [src/ScheduleFunctions.cpp:228-264]()

---

## Scheduling Directive Implementation

### Split Operation

User code: `f.split(x, xo, xi, 4, TailStrategy::GuardWithIf)`

This adds a `Split` record to the schedule [src/Func.cpp:1265-1350]():

```mermaid
graph LR
    BEFORE["dims: [x, y]<br/>splits: []"]
    SPLIT["Split(old_var='x'<br/>outer='xo'<br/>inner='xi'<br/>factor=4<br/>tail=GuardWithIf)"]
    AFTER["dims: [xi, xo, y]<br/>splits: [Split(...)]"]
    
    BEFORE --> SPLIT
    SPLIT --> AFTER
```

The `dims` list is updated to replace `x` with `xo` and `xi`, with `xi` innermost.

**Sources:** [src/Func.cpp:1265-1350]()

### Fuse Operation

User code: `f.fuse(x, y, fused)`

This creates a `Split` record with `split_type = FuseVars` [src/Func.cpp:1400-1450]():

```mermaid
graph LR
    BEFORE["dims: [x, y, z]"]
    FUSE["Split(old_var='fused'<br/>outer='x'<br/>inner='y'<br/>split_type=FuseVars)"]
    AFTER["dims: [fused, z]"]
    
    BEFORE --> FUSE
    FUSE --> AFTER
```

During lowering, this generates: `let fused = x + y * x.extent`

**Sources:** [src/Func.cpp:1400-1450]()

### Reorder Operation

User code: `f.reorder(xi, xo, y)` 

This simply reorders the `dims` vector [src/Func.cpp:1500-1550]():

```mermaid
graph LR
    BEFORE["dims: [y, xi, xo]"]
    REORDER["Reorder(xi, xo, y)"]
    AFTER["dims: [xi, xo, y]"]
    
    BEFORE --> REORDER
    REORDER --> AFTER
```

No new `Split` records are added; the dims list is directly manipulated.

**Sources:** [src/Func.cpp:1500-1550]()

### Compute_at and Store_at

The `compute_at(producer, consumer, var)` directive specifies where in `consumer`'s loop nest to compute/store `producer` [src/Func.cpp:700-800]():

```mermaid
graph TD
    CONSUMER["consumer(x, y)"]
    PRODUCER["producer.compute_at(consumer, y)"]
    
    NEST["Consumer Loop Nest:<br/>for y:<br/>  for x:<br/>    consumer(x,y) = ..."]
    
    INSERT["Insert producer loop nest<br/>at y level"]
    
    RESULT["for y:<br/>  for x_prod:<br/>    producer(x_prod) = ...<br/>  for x:<br/>    consumer(x,y) = ..."]
    
    CONSUMER --> NEST
    PRODUCER --> INSERT
    NEST --> INSERT
    INSERT --> RESULT
```

This sets `producer`'s `LoopLevel` to reference the `y` loop in `consumer`, which later inserts the producer's realization at that point during `schedule_functions()` [src/ScheduleFunctions.cpp:1000-2000]().

**Sources:** [src/Func.cpp:700-800](), [src/ScheduleFunctions.cpp:1000-2000]()

---

## Predicate and Let Statement Ordering

The `build_loop_nest` function performs sophisticated reordering of predicates and let statements to improve bounds inference [src/ScheduleFunctions.cpp:332-407]():

### Ordering Rules

1. **Let Statements**: Move pure `LetStmt` nodes outward as far as their dependencies allow
   - Goal: Make bounds inference tighter by having let definitions available earlier
   - Only pure lets can move (no side effects)

2. **If Predicates**: Move predicate guards outward when they don't depend on loop variables
   - Goal: Allow bounds inference to use predicate information to trim domains
   - Cannot move predicates containing impure calls

3. **IfInner Predicates**: Fused loop guards stay inside `For` loops
   - These are added for fused loops to ensure iterations stay in bounds
   - Format: `if (likely(var >= var.loop_min) && likely(var <= var.loop_max))`

```mermaid
graph TD
    START["Initial order after<br/>split application"]
    LETS["Move pure LetStmts<br/>outward"]
    IFINNER["Move IfInner predicates<br/>outward (but not past For)"]
    IFS["Move If predicates<br/>outward"]
    DONE["Final order:<br/>Outer lets/ifs -> For loops -> Inner predicates"]
    
    START --> LETS
    LETS --> IFINNER
    IFINNER --> IFS
    IFS --> DONE
```

**Sources:** [src/ScheduleFunctions.cpp:332-407]()

### Example Transformation

Before reordering:
```
for x:
  let a = x / 4
  if (likely(x < 100)):
    for y:
      body
```

After reordering:
```
let a = x / 4
if (likely(x < 100)):
  for x:
    for y:
      body
```

This allows bounds inference to know that `x < 100` for the entire loop nest.

**Sources:** [src/ScheduleFunctions.cpp:332-407]()

---

## Reduction Domain Handling

Reduction domains (RDoms) introduce reduction variables (RVars) that appear alongside pure variables in update definitions.

### RVar Processing

```mermaid
graph TD
    RDOM["ReductionDomain<br/>rvars: [(r.x, 0, 10), (r.y, 0, 20)]"]
    SCHEDULE["Update Schedule<br/>dims: [r.xi, r.xo, r.y, x, y]"]
    PRED["split_predicate()<br/>from RDom where clause"]
    BOUNDS["Add .loop_min/.loop_max<br/>for each RVar"]
    
    RDOM --> SCHEDULE
    RDOM --> PRED
    SCHEDULE --> BOUNDS
    PRED --> BOUNDS
```

RVars are treated similarly to pure Vars in the dims list, but have additional properties:
- They can be marked with `is_rvar()` to distinguish them
- They contribute predicates from the reduction domain's where clause
- They cannot use certain tail strategies (e.g., `RoundUp` changes meaning)

**Sources:** [src/ScheduleFunctions.cpp:213-216](), [src/ScheduleFunctions.cpp:456-464]()

### Reduction Predicate Injection

The reduction domain predicate (from `.where()` clauses) is split and injected into the loop nest [src/ScheduleFunctions.cpp:320-328]():

```cpp
for (Expr pred : def.split_predicate()) {
    pred = qualify(prefix, pred);
    pred = likely(pred);
    pred_container.emplace_back(Container::If, 0, "", pred);
}
```

These predicates are then reordered along with other If statements to optimize bounds inference.

**Sources:** [src/ScheduleFunctions.cpp:320-328]()

---

## Fused Loop Nest Construction

When stages are fused with `compute_with()`, special predicates ensure iterations stay in bounds [src/ScheduleFunctions.cpp:300-318]():

```mermaid
graph TD
    FUSED["f.compute_with(g, y)"]
    ALIGN["Determine alignment<br/>AlignStart/AlignEnd/NoAlign"]
    GUARDS["Add fused loop guards<br/>if (var >= min && var <= max)"]
    NEST["Build combined loop nest<br/>with both stages"]
    
    FUSED --> ALIGN
    ALIGN --> GUARDS
    GUARDS --> NEST
```

For each fused dimension not at the outermost level, two guards are added:
- `if (likely(var >= var.loop_min))`
- `if (likely(var <= var.loop_max))`

These are marked as `Container::IfInner` to prevent them from moving outside the loop.

**Sources:** [src/ScheduleFunctions.cpp:300-318]()

---

## Specialization Handling

Specializations allow different schedules for different runtime conditions [src/ScheduleFunctions.cpp:522-543]():

```mermaid
graph TD
    DEFAULT["Default schedule<br/>build_loop_nest(def)"]
    SPEC1["Specialization 1<br/>condition && build_loop_nest(spec1.def)"]
    SPEC2["Specialization 2<br/>condition && build_loop_nest(spec2.def)"]
    FAIL["specialize_fail<br/>AssertStmt(false, error)"]
    
    IF1["IfThenElse(spec2.cond,<br/>spec2_nest, default_nest)"]
    IF2["IfThenElse(spec1.cond,<br/>spec1_nest, if1)"]
    
    DEFAULT --> IF1
    SPEC2 --> IF1
    IF1 --> IF2
    SPEC1 --> IF2
    FAIL -.-> IF1
```

Each specialization's loop nest is built independently, then wrapped in conditionals checking the specialization condition.

**Sources:** [src/ScheduleFunctions.cpp:522-543]()

---

## Integration with Other Passes

### Input: Schedule from Frontend

The loop nest construction pass receives `Function` objects with populated `FuncSchedule` and `StageSchedule` data from the frontend API [src/Func.cpp:1-2000]().

### Output: Loop Nests for Bounds Inference

The constructed loop nests are passed to BoundsInference [src/BoundsInference.cpp:1-1000](), which:
- Analyzes the loop nests to determine regions accessed
- Propagates bounds through the loop structure
- Uses predicate information for tighter bounds

### Output: Loop Nests for Storage Flattening

After bounds inference, StorageFlattening [src/StorageFlattening.cpp:1-500]() processes the loop nests to:
- Flatten multi-dimensional accesses
- Compute storage strides
- Insert allocation nodes

**Sources:** [src/ScheduleFunctions.cpp:1-2500](), [src/BoundsInference.cpp:1-100](), [src/StorageFlattening.cpp:1-100]()

---

## Summary

Loop Nest Construction transforms user scheduling directives into concrete IR:

| Concept | Frontend Representation | IR Representation |
|---------|------------------------|-------------------|
| Split | `split(x, xo, xi, 4)` | `LetStmt` for `xo`, `xi`; `For` loops for both |
| Fuse | `fuse(x, y, f)` | `LetStmt` for `f = x + y*extent` |
| Reorder | `reorder(xi, xo, y)` | Change `For` loop nesting order |
| Parallel | `parallel(x)` | `For` with `ForType::Parallel` |
| Vectorize | `vectorize(x)` | `For` with `ForType::Vectorized` |
| compute_at | `prod.compute_at(cons, y)` | Insert producer loop nest at `y` level in consumer |

The pass ensures that:
- All scheduling directives are correctly translated to IR
- Predicates are properly ordered for optimal bounds inference
- Tail cases are handled according to the specified strategy
- Reduction domains are correctly integrated with pure variables

**Sources:** [src/ScheduleFunctions.cpp:1-2500](), [src/Func.cpp:1-2000](), [src/ApplySplit.cpp:1-300]()

---

# Page: Storage Optimization

# Storage Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AllocationBoundsInference.cpp](src/AllocationBoundsInference.cpp)
- [src/Bounds.cpp](src/Bounds.cpp)
- [src/Bounds.h](src/Bounds.h)
- [src/BoundsInference.cpp](src/BoundsInference.cpp)
- [src/Func.cpp](src/Func.cpp)
- [src/Func.h](src/Func.h)
- [src/Function.cpp](src/Function.cpp)
- [src/Function.h](src/Function.h)
- [src/Pipeline.cpp](src/Pipeline.cpp)
- [src/Pipeline.h](src/Pipeline.h)
- [src/Schedule.cpp](src/Schedule.cpp)
- [src/Schedule.h](src/Schedule.h)
- [src/ScheduleFunctions.cpp](src/ScheduleFunctions.cpp)
- [src/StorageFlattening.cpp](src/StorageFlattening.cpp)
- [src/WrapCalls.cpp](src/WrapCalls.cpp)
- [src/WrapCalls.h](src/WrapCalls.h)
- [test/correctness/bounds_query_respects_specialize_fail.cpp](test/correctness/bounds_query_respects_specialize_fail.cpp)

</details>



## Purpose and Scope

Storage Optimization in Halide encompasses the transformation of multi-dimensional buffer representations into optimized linear memory layouts. This system determines how functions are stored in memory, including dimension ordering, alignment, folding, and the conversion from multi-dimensional indexing to flat linear indices.

This page covers:
- Storage dimension configuration and permutation
- The storage flattening transformation pass
- Allocation bounds inference (distinct from compute bounds)
- Storage folding for sliding window optimizations
- Memory type selection and constraints

For information about compute bounds and loop bounds inference, see [Bounds and Allocation Inference](#4.2). For loop nest construction and scheduling, see [Loop Nest Construction](#4.3).

---

## Storage Dimension Configuration

### Overview

Storage dimensions define how a function's multi-dimensional buffer is laid out in memory. Unlike the function's compute dimensions (its arguments), storage dimensions can be reordered, aligned, and bounded independently.

### StorageDim Structure

The `StorageDim` structure defines storage properties for each dimension:

[src/Schedule.h:412-417]()

| Field | Type | Purpose |
|-------|------|---------|
| `var` | `string` | The dimension variable name |
| `alignment` | `Expr` | Allocation extent rounding (e.g., align to 32 for SIMD) |
| `bound` | `Expr` | Maximum allocation size override |
| `for_type` | `ForType` | For type (used in folding decisions) |

### Storage Scheduling API

Functions expose scheduling methods to configure storage layout:

```
Func f;
f.reorder_storage(y, x);        // Store y innermost, x outermost
f.align_storage(x, 32);         // Round up x allocation to multiple of 32
f.bound_storage(x, 1024);       // Cap x allocation at 1024
f.fold_storage(x, 8);           // Ring buffer: fold x modulo 8
```

These directives are stored in `FuncSchedule::storage_dims()` and processed during storage flattening.

**Sources:** [src/Schedule.h:412-417](), [src/Function.cpp:1-600](), [src/Func.cpp:1-500]()

---

## The Storage Flattening Pass

### Purpose

The `storage_flattening()` pass transforms Halide IR from multi-dimensional buffer operations to flat, linearized memory accesses. It:
1. Converts `Realize` nodes into `Allocate` nodes with computed sizes
2. Flattens multi-dimensional `Provide` (store) operations
3. Flattens multi-dimensional `Call` (load) operations
4. Applies storage dimension reordering and alignment

### Pass Architecture

```mermaid
graph TD
    Input["IR with Realize nodes<br/>Multi-dimensional indexing"]
    Flatten["FlattenDimensions<br/>IRMutator"]
    Realize["visit(Realize*)"]
    Provide["visit(Provide*)"]
    Call["visit(Call*)"]
    Output["IR with Allocate nodes<br/>Linear indexing"]
    
    Input --> Flatten
    Flatten --> Realize
    Flatten --> Provide
    Flatten --> Call
    
    Realize --> ComputeSize["Compute allocation size<br/>Apply alignment/bounds"]
    Realize --> CreateAlloc["Create Allocate node<br/>Create halide_buffer_t"]
    
    Provide --> FlattenStore["Flatten store indices<br/>f(x,y) → f[linear_idx]"]
    
    Call --> FlattenLoad["Flatten load indices<br/>f(x,y) → f[linear_idx]"]
    
    ComputeSize --> Output
    CreateAlloc --> Output
    FlattenStore --> Output
    FlattenLoad --> Output
```

**Sources:** [src/StorageFlattening.cpp:1-50](), [src/StorageFlattening.cpp:111-230]()

### Index Flattening Logic

The `flatten_args()` method converts multi-dimensional coordinates to a linear index:

[src/StorageFlattening.cpp:54-107]()

For **internal allocations** (tracked in `realizations` scope):
```
index = (x - x.min) * x.stride + (y - y.min) * y.stride + ...
```

For **external buffers**:
```
index = x * x.stride + y * y.stride + ... - (x.min * x.stride + y.min * y.stride + ...)
```

The distinction optimizes for different access patterns:
- Internal: Expect cancellation between coordinates and mins
- External: Pull the base offset outside loops (mins/strides are symbolic)

**Constant offset peeling:** The flattening extracts constant additive terms:

[src/StorageFlattening.cpp:72-79]()

```cpp
// f(x+1, y+2) becomes:
// base_index + 1*x.stride + 2*y.stride
// where constant_term = 1*x.stride + 2*y.stride
```

This allows multiple stencil taps to share the same base address calculation.

**Sources:** [src/StorageFlattening.cpp:54-107]()

---

## Allocation Size Computation

### Realize to Allocate Transformation

The `visit(const Realize *)` method transforms `Realize` nodes into `Allocate` nodes:

```mermaid
graph LR
    Realize["Realize node<br/>bounds: [min, extent]<br/>types, condition"]
    
    Process["Process Storage Dims"]
    
    Compute["Compute Sizes"]
    
    Allocate["Allocate node<br/>allocation_extents<br/>memory_type"]
    
    Buffer["Create halide_buffer_t<br/>with mins, extents, strides"]
    
    Realize --> Process
    Process --> Compute
    Compute --> Allocate
    Allocate --> Buffer
    
    Process --> Permutation["Apply storage_permutation"]
    Process --> Alignment["Apply alignment directives"]
    Process --> Bounds["Apply bound constraints"]
    
    Permutation --> Compute
    Alignment --> Compute
    Bounds --> Compute
```

**Sources:** [src/StorageFlattening.cpp:111-177]()

### Storage Permutation

Storage dimensions can be reordered relative to compute dimensions:

[src/StorageFlattening.cpp:143-177]()

```cpp
// Function: f(x, y, z)
// Storage order via f.reorder_storage(z, x, y):
storage_permutation = [2, 0, 1]  // z innermost, then x, then y
```

This affects stride calculation in the flattened layout.

### Alignment and Bounds

**Alignment** rounds allocation extents up to multiples:

[src/StorageFlattening.cpp:163-168]()

```cpp
if (alignment.defined()) {
    allocation_extent = ((extent + alignment - 1) / alignment) * alignment;
}
```

**Bounds** override computed extents with explicit limits:

[src/StorageFlattening.cpp:149-162]()

```cpp
if (bound.defined()) {
    // Assert extent <= bound
    // Use bound as allocation extent
    extent = bound;
}
```

### Stride Calculation

Strides are computed based on the storage permutation:

[src/StorageFlattening.cpp:222-239]()

```cpp
// Innermost dimension: stride = 1
// Other dimensions: stride[i] = stride[i-1] * extent[i-1]
// in storage_permutation order
```

For a 3D buffer with default storage order `(x, y, z)`:
- `z.stride = 1` (innermost)
- `y.stride = z.extent`
- `x.stride = y.extent * z.extent`

**Sources:** [src/StorageFlattening.cpp:111-239]()

---

## Storage Folding (Ring Buffers)

### Concept

Storage folding reduces memory allocation by reusing memory locations in a cyclic pattern. This is useful for sliding window algorithms where only a subset of computed values are live at any time.

### Configuration

```cpp
Func f;
Var x, y;
f(x, y) = ...;

// Allocate only 8 rows, fold over y
f.store_at(g, y).compute_at(g, y).fold_storage(y, 8);
```

### Implementation

Storage folding adds an extra "folded" dimension to the allocation:

[src/StorageFlattening.cpp:173-177]()

```cpp
if (is_ring_buffered) {
    storage_permutation.push_back(storage_dims.size());
    allocation_extents[storage_dims.size()] = extents[storage_dims.size()];
}
```

The folded dimension is computed modulo the fold factor during index calculation.

### Memory Savings Example

```
Without folding:
  f(x, y) for y in [0, 1000], x in [0, 100]
  Allocation: 100 * 1001 elements

With f.fold_storage(y, 3):
  Allocation: 100 * 3 elements
  f(x, y=5) stored at same location as f(x, y=2)
```

**Sources:** [src/StorageFlattening.cpp:142-177](), [src/Schedule.h:400-450]()

---

## Memory Type Selection

### Memory Types

Halide supports various memory storage locations:

[src/StorageFlattening.cpp:111-118]()

| MemoryType | Description | Example Use Case |
|------------|-------------|------------------|
| `Auto` | Default heap allocation | General purpose |
| `Heap` | Explicit heap | Large buffers |
| `Stack` | Stack allocation | Small buffers, fast access |
| `Register` | Register allocation | Scalars, reduction accumulators |
| `GPUShared` | GPU shared memory | Cooperative thread groups |
| `GPUTexture` | GPU texture memory | Image sampling operations |
| `LockedCache` | Locked cache lines | Real-time systems |

### GPU Texture Handling

GPU textures require special treatment:

[src/StorageFlattening.cpp:114-118]()

```cpp
if (op->memory_type == MemoryType::GPUTexture) {
    textures.insert(op->name);
}
```

Texture allocations track which buffers need texture-specific operations (sampling, filtering) and prevent certain optimizations.

### Memory Type Propagation

The `in_gpu` flag tracks GPU kernel scope:

[src/StorageFlattening.cpp:45]()

```cpp
bool in_gpu = false;
```

This affects:
- Load/store instruction selection
- Synchronization requirements
- Memory space qualifiers in generated code

**Sources:** [src/StorageFlattening.cpp:111-118](), [src/StorageFlattening.cpp:45]()

---

## Relationship to Other Passes

### Integration with Bounds Inference

Storage flattening depends on bounds inference results:

```mermaid
graph TD
    BoundsInf["BoundsInference Pass<br/>(4.2)"]
    AllocBounds["AllocationBoundsInference<br/>Compute allocation extents"]
    StorageFlat["StorageFlattening<br/>Create Allocate nodes<br/>Flatten indices"]
    CodeGen["Code Generation<br/>(6.x)"]
    
    BoundsInf --> AllocBounds
    AllocBounds --> StorageFlat
    StorageFlat --> CodeGen
    
    BoundsInf --> ComputeBounds["Compute bounds<br/>func.min, func.max"]
    AllocBounds --> AllocSize["Allocation bounds<br/>func.min_realized<br/>func.extent_realized"]
    
    ComputeBounds --> AllocBounds
    AllocSize --> StorageFlat
```

Key distinction:
- **Compute bounds** (`func.min`, `func.max`): Range of values computed
- **Allocation bounds** (`func.min_realized`, `func.extent_realized`): Memory allocation size

Allocation bounds may be larger due to alignment, explicit bounds, or storage optimization.

**Sources:** [src/BoundsInference.cpp:1-100](), [src/AllocationBoundsInference.cpp:1-120](), [src/StorageFlattening.cpp:111-177]()

### Buffer Object Creation

Storage flattening creates `halide_buffer_t` objects for each allocation:

[src/StorageFlattening.cpp:200-211]()

```cpp
BufferBuilder builder;
builder.host = Variable::make(Handle(), op->name);
builder.type = op->types[0];
builder.dimensions = dims;

for (int i = 0; i < dims; i++) {
    builder.mins.push_back(min_var[i]);
    builder.extents.push_back(extent_var[i]);
    builder.strides.push_back(stride_var[i]);
}
stmt = LetStmt::make(op->name + ".buffer", builder.build(), stmt);
```

This buffer descriptor is used by:
- Runtime memory allocation functions
- Device memory management (GPU buffers)
- Buffer argument passing

**Sources:** [src/StorageFlattening.cpp:200-211]()

---

## Key Classes and Functions

### Primary Implementation

| Entity | Type | Purpose |
|--------|------|---------|
| `FlattenDimensions` | Class | Main IRMutator for storage flattening |
| `flatten_args()` | Method | Converts multi-dim indices to linear |
| `visit(const Realize *)` | Method | Transforms Realize → Allocate |
| `visit(const Provide *)` | Method | Flattens store operations |
| `visit(const Call *)` | Method | Flattens load operations |
| `storage_flattening()` | Function | Entry point for the pass |

[src/StorageFlattening.cpp:29-38](), [src/StorageFlattening.cpp:54-107](), [src/StorageFlattening.cpp:111-300]()

### Storage Configuration API

| Entity | Type | Purpose |
|--------|------|---------|
| `StorageDim` | Struct | Storage dimension properties |
| `Func::reorder_storage()` | Method | Set dimension order in memory |
| `Func::align_storage()` | Method | Set dimension alignment |
| `Func::bound_storage()` | Method | Cap dimension allocation size |
| `Func::fold_storage()` | Method | Enable ring buffer optimization |
| `FuncSchedule::storage_dims()` | Method | Access storage configuration |

[src/Schedule.h:412-417](), [src/Func.h:1-100](), [src/Function.h:1-200]()

### Helper Functions

| Entity | Type | Purpose |
|--------|------|---------|
| `make_shape_var()` | Method | Create min/extent/stride variables |
| `compute_loop_bounds_after_split()` | Function | Compute bounds after split transforms |

[src/StorageFlattening.cpp:47-52]()

**Sources:** [src/StorageFlattening.cpp:1-500](), [src/Schedule.h:412-450](), [src/Function.h:1-300]()

---

## Examples

### Example 1: Basic Storage Flattening

**Input IR:**
```
Realize f<int32>:
  bounds: [(0, 100), (0, 100)]
  Provide f:
    args: [x, y]
    values: [x + y]
```

**After Storage Flattening:**
```
Allocate f<int32>:
  extents: [100, 100]
  memory_type: Auto
LetStmt f.min.0 = 0
LetStmt f.extent.0 = 100
LetStmt f.stride.0 = 1
LetStmt f.min.1 = 0
LetStmt f.extent.1 = 100
LetStmt f.stride.1 = 100
LetStmt f.buffer = <halide_buffer_t>
  Store f:
    index: (x - 0) * 1 + (y - 0) * 100
    value: x + y
```

### Example 2: Storage Reordering

```cpp
Func f;
Var x, y, z;
f(x, y, z) = x + y + z;
f.reorder_storage(z, x, y);  // z innermost, y outermost
```

**Resulting stride layout:**
- `z.stride = 1`
- `x.stride = z.extent`
- `y.stride = z.extent * x.extent`

Access `f(i, j, k)` becomes: `f[i * z.extent + j * z.extent * x.extent + k]`

### Example 3: Aligned Storage

```cpp
Func f;
Var x, y;
f(x, y) = ...;
f.align_storage(x, 32);  // Align x to 32-element boundaries
```

If computed extent is 100:
- Allocation extent becomes 128 (next multiple of 32)
- Enables efficient SIMD operations with aligned loads

**Sources:** [src/StorageFlattening.cpp:54-300](), [src/Func.cpp:1-1000]()

---

# Page: IR System and Optimization

# IR System and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CodeGen_C.cpp](src/CodeGen_C.cpp)
- [src/CodeGen_C.h](src/CodeGen_C.h)
- [src/CodeGen_D3D12Compute_Dev.cpp](src/CodeGen_D3D12Compute_Dev.cpp)
- [src/CodeGen_D3D12Compute_Dev.h](src/CodeGen_D3D12Compute_Dev.h)
- [src/CodeGen_GPU_Dev.cpp](src/CodeGen_GPU_Dev.cpp)
- [src/CodeGen_GPU_Dev.h](src/CodeGen_GPU_Dev.h)
- [src/CodeGen_Metal_Dev.cpp](src/CodeGen_Metal_Dev.cpp)
- [src/CodeGen_Metal_Dev.h](src/CodeGen_Metal_Dev.h)
- [src/CodeGen_OpenCL_Dev.cpp](src/CodeGen_OpenCL_Dev.cpp)
- [src/CodeGen_OpenCL_Dev.h](src/CodeGen_OpenCL_Dev.h)
- [src/CodeGen_PTX_Dev.h](src/CodeGen_PTX_Dev.h)
- [src/CodeGen_Vulkan_Dev.cpp](src/CodeGen_Vulkan_Dev.cpp)
- [src/CodeGen_WebGPU_Dev.cpp](src/CodeGen_WebGPU_Dev.cpp)
- [src/Expr.h](src/Expr.h)
- [src/FuseGPUThreadLoops.cpp](src/FuseGPUThreadLoops.cpp)
- [src/IR.cpp](src/IR.cpp)
- [src/IR.h](src/IR.h)
- [src/IRMatch.cpp](src/IRMatch.cpp)
- [src/IRMatch.h](src/IRMatch.h)
- [src/IROperator.cpp](src/IROperator.cpp)
- [src/IROperator.h](src/IROperator.h)
- [src/IRPrinter.cpp](src/IRPrinter.cpp)
- [src/IRPrinter.h](src/IRPrinter.h)
- [src/Simplify.cpp](src/Simplify.cpp)
- [src/Simplify_Add.cpp](src/Simplify_Add.cpp)
- [src/Simplify_And.cpp](src/Simplify_And.cpp)
- [src/Simplify_Call.cpp](src/Simplify_Call.cpp)
- [src/Simplify_Div.cpp](src/Simplify_Div.cpp)
- [src/Simplify_EQ.cpp](src/Simplify_EQ.cpp)
- [src/Simplify_LT.cpp](src/Simplify_LT.cpp)
- [src/Simplify_Max.cpp](src/Simplify_Max.cpp)
- [src/Simplify_Min.cpp](src/Simplify_Min.cpp)
- [src/Simplify_Mod.cpp](src/Simplify_Mod.cpp)
- [src/Simplify_Mul.cpp](src/Simplify_Mul.cpp)
- [src/Simplify_Or.cpp](src/Simplify_Or.cpp)
- [src/Simplify_Select.cpp](src/Simplify_Select.cpp)
- [src/Simplify_Sub.cpp](src/Simplify_Sub.cpp)
- [src/runtime/ptx_dev.ll](src/runtime/ptx_dev.ll)
- [test/correctness/metal_precompiled_shaders.cpp](test/correctness/metal_precompiled_shaders.cpp)
- [test/correctness/simplify.cpp](test/correctness/simplify.cpp)
- [test/correctness/vector_shuffle.cpp](test/correctness/vector_shuffle.cpp)

</details>



Halide's Intermediate Representation (IR) is a tree-structured representation of computation that serves as the foundation for all optimization passes. The IR is generated from the frontend API (page 3) and consumed by code generation backends (page 6). All transformation passes operate by traversing and mutating the IR tree using the visitor/mutator pattern.

## IR Node Hierarchy

The IR consists of two node categories: `Expr` (expressions that produce values) and `Stmt` (statements with side effects). All nodes derive from `IRNode` and use reference-counted pointers (`IntrusivePtr`) for memory management.

**IR Node Type Hierarchy**
```mermaid
graph TD
    IRNode["IRNode<br/>(base class)"]
    IRNode --> ExprNode["ExprNode&lt;T&gt;<br/>(src/Expr.h:83-243)"]
    IRNode --> StmtNode["StmtNode&lt;T&gt;<br/>(src/Expr.h:245-310)"]
    
    ExprNode --> IntImm["IntImm"]
    ExprNode --> Add["Add"]
    ExprNode --> Mul["Mul"]
    ExprNode --> Load["Load"]
    ExprNode --> Call["Call"]
    ExprNode --> Ramp["Ramp"]
    ExprNode --> Cast["Cast"]
    
    StmtNode --> For["For"]
    StmtNode --> Store["Store"]
    StmtNode --> Allocate["Allocate"]
    StmtNode --> LetStmt["LetStmt"]
    StmtNode --> IfThenElse["IfThenElse"]
    
    Add --> AddMake["Add::make(a, b)"]
    For --> ForMake["For::make(name, min, extent, ...)"]
```

The complete node type enumeration is defined in `IRNodeType` enum. Each node type has a static `make()` factory method and participates in the visitor pattern via `accept()`.

Sources: [src/Expr.h:24-79](), [src/IR.h:36-482](), [src/IR.cpp:13-421]()

**Key Expression Node Types**

| Node Class | Factory Method | Purpose |
|------------|---------------|---------|
| `IntImm`, `UIntImm`, `FloatImm` | `IntImm::make(type, value)` | Constant literals |
| `Add`, `Sub`, `Mul`, `Div`, `Mod` | `Add::make(a, b)` | Arithmetic operations |
| `Min`, `Max` | `Min::make(a, b)` | Min/max operations |
| `EQ`, `NE`, `LT`, `LE`, `GT`, `GE` | `EQ::make(a, b)` | Comparisons |
| `And`, `Or`, `Not` | `And::make(a, b)` | Boolean logic |
| `Select` | `Select::make(cond, true_val, false_val)` | Ternary conditional |
| `Load` | `Load::make(type, name, index, ...)` | Memory read |
| `Call` | `Call::make(type, name, args, ...)` | Function call or intrinsic |
| `Cast` | `Cast::make(type, value)` | Type conversion |
| `Ramp` | `Ramp::make(base, stride, lanes)` | Vector of consecutive values |
| `Broadcast` | `Broadcast::make(value, lanes)` | Replicate scalar to vector |
| `Let` | `Let::make(name, value, body)` | Expression-level variable binding |

Sources: [src/IR.h:40-288](), [src/IR.cpp:13-303]()

**Key Statement Node Types**

| Node Class | Factory Method | Purpose |
|------------|---------------|---------|
| `LetStmt` | `LetStmt::make(name, value, body)` | Statement-level variable binding |
| `For` | `For::make(name, min, extent, for_type, ...)` | Loop construct |
| `Store` | `Store::make(name, value, index, ...)` | Memory write |
| `Provide` | `Provide::make(name, values, args, ...)` | Multi-dimensional store |
| `Allocate` | `Allocate::make(name, type, extents, ...)` | Allocate buffer |
| `Free` | `Free::make(name)` | Free buffer |
| `Realize` | `Realize::make(name, types, bounds, ...)` | Allocate multi-dimensional buffer |
| `Block` | `Block::make(first, rest)` | Sequential statement composition |
| `IfThenElse` | `IfThenElse::make(cond, then, else)` | Conditional branching |
| `ProducerConsumer` | `ProducerConsumer::make(name, is_producer, body)` | Mark producer/consumer regions |

Sources: [src/IR.h:292-448](), [src/IR.cpp:305-421]()

For detailed information on the IR node structure and the visitor/mutator pattern, see page 5.1.

## IR Transformation Pipeline

The IR undergoes multiple transformation passes, each implemented as an `IRMutator` subclass. The passes are applied in a specific order within the lowering pipeline (see page 4.1 for the complete lowering sequence).

**Major IR Transformation Passes**
```mermaid
graph LR
    Func["Func definitions"] --> Lower["lower()"]
    Lower --> Stmt1["Stmt (initial IR)"]
    
    Stmt1 --> Simplify["simplify()<br/>(Simplify class)"]
    Simplify --> Stmt2["Simplified IR"]
    
    Stmt2 --> Bounds["bounds_inference()<br/>(BoundsInference)"]
    Bounds --> Stmt3["IR + allocation bounds"]
    
    Stmt3 --> Storage["storage_flattening()<br/>(StorageFlatten)"]
    Storage --> Stmt4["Flattened storage"]
    
    Stmt4 --> Vectorize["vectorize_loops()<br/>(VectorizeLoops)"]
    Vectorize --> Stmt5["Vectorized IR"]
    
    Stmt5 --> CSE["common_subexpression_elimination()<br/>(CSE)"]
    CSE --> Stmt6["CSE-optimized IR"]
    
    Stmt6 --> CodeGen["Code generation"]
```

Sources: [src/Lower.cpp:428-567](), [src/Simplify.cpp:363-395](), [src/BoundsInference.cpp](), [src/StorageFlattening.cpp](), [src/VectorizeLoops.cpp]()

## Simplification

The `Simplify` class (`src/Simplify.cpp`) is a core IR transformation pass that performs algebraic simplification, constant folding, and dead code elimination. It is invoked multiple times throughout the lowering pipeline.

**Simplify Class Architecture**
```mermaid
graph TD
    Simplify["Simplify<br/>(IRMutator)"]
    
    Simplify --> ExprInfo["ExprInfo<br/>bounds/alignment tracking"]
    Simplify --> ScopedFact["ScopedFact<br/>contextual reasoning"]
    Simplify --> VarInfo["VarInfo<br/>variable substitution"]
    
    ExprInfo --> Bounds["ConstantInterval bounds"]
    ExprInfo --> Alignment["ModulusRemainder alignment"]
    
    ScopedFact --> Truths["truths: set&lt;Expr&gt;"]
    ScopedFact --> Falsehoods["falsehoods: set&lt;Expr&gt;"]
    
    VarInfo --> Replacement["replacement: Expr"]
```

The simplifier maintains three key data structures:
- **`ExprInfo`**: Tracks bounds (`ConstantInterval`) and alignment (`ModulusRemainder`) for each subexpression
- **`ScopedFact`**: Maintains proven facts (truths/falsehoods) in the current scope for contextual reasoning
- **`VarInfo`**: Tracks variable substitutions and usage counts

**Main simplification entry points:**
- `simplify(Expr)` - Simplifies an expression
- `simplify(Stmt)` - Simplifies a statement
- `can_prove(Expr)` - Proves boolean expressions true via simplification

Sources: [src/Simplify.cpp:18-52](), [src/Simplify_Internal.h](), [src/Simplify.cpp:363-395](), [src/Simplify.cpp:409-484]()

For details on the `IRMatcher` pattern matching system and rewrite rules, see page 5.2.

## Vectorization

The `VectorizeLoops` pass (`src/VectorizeLoops.cpp`) converts scalar loops into vector operations. It identifies loops marked with `vectorize()` scheduling directives and replaces scalar operations with their vector equivalents.

**Vectorization Process**
```mermaid
graph LR
    ScalarLoop["for x:<br/>  f[x] = g[x] + 1"] --> Replace["replace_var(x, ramp)"]
    Replace --> VectorLoop["f[ramp] = g[ramp] + broadcast(1)"]
    VectorLoop --> Scalarize["scalarize if needed"]
    Scalarize --> Result["Vectorized or scalar code"]
```

Key mechanisms:
- **Replacement**: Loop variable `x` replaced with `Ramp(base, 1, lanes)` expression
- **Predication**: Out-of-bounds lanes handled via `if_then_else()` selection
- **Deinterleaving**: `Deinterleave` pass restructures interleaved loads/stores

The `Deinterleave` pass is applied after vectorization to optimize memory access patterns.

Sources: [src/VectorizeLoops.cpp](), [src/Deinterleave.cpp]()

For details on vectorization strategies, predication, and deinterleaving, see page 5.3.

## Type System

Halide's type system is defined by the `Type` class (`src/Type.h`) and the C-compatible `halide_type_t` struct. Types specify the element type (int/uint/float/handle), bit width, and lane count for vectors.

**Type Representation**
```mermaid
graph TD
    Type["Type<br/>(Halide::Type)"]
    Type --> Code["TypeCode code<br/>(Int/UInt/Float/Handle)"]
    Type --> Bits["int bits<br/>(8/16/32/64)"]
    Type --> Lanes["int lanes<br/>(vector width)"]
    
    Type --> HalideTypeT["halide_type_t<br/>(C struct)"]
    HalideTypeT --> CCode["uint8_t code"]
    HalideTypeT --> CBits["uint8_t bits"]
    HalideTypeT --> CLanes["uint16_t lanes"]
```

**Type construction examples:**
- `Int(32)` - 32-bit signed integer scalar
- `UInt(8, 16)` - 16-lane vector of 8-bit unsigned integers
- `Float(32)` - 32-bit floating-point scalar
- `Handle()` - Opaque pointer type

**Handle types** represent C++ pointers and support type introspection via `halide_handle_cplusplus_type` for proper C++ name mangling.

Sources: [src/Type.h:17-361](), [src/Type.cpp](), [src/runtime/HalideRuntime.h:222-285]()

For details on type checking, handle types, and C++ name mangling, see page 5.4.

## IR Traversal and Mutation

All IR analysis and transformation is implemented using the visitor pattern via two base classes: `IRVisitor` (read-only traversal) and `IRMutator` (transforming traversal).

**Visitor and Mutator Pattern**
```mermaid
graph TD
    IRVisitor["IRVisitor<br/>(src/IRVisitor.h)"]
    IRMutator["IRMutator<br/>(src/IRMutator.h)"]
    
    IRVisitor --> VisitExpr["visit(const Add*)<br/>visit(const Mul*)<br/>..."]
    IRVisitor --> VisitStmt["visit(const For*)<br/>visit(const Store*)<br/>..."]
    
    IRMutator --> MutateExpr["visit(const Add*): Expr<br/>visit(const Mul*): Expr<br/>..."]
    IRMutator --> MutateStmt["visit(const For*): Stmt<br/>visit(const Store*): Stmt<br/>..."]
    
    IRVisitor --> Examples1["IRGraphVisitor<br/>ExprUsesVar<br/>TypeInfoGatherer"]
    IRMutator --> Examples2["Simplify<br/>BoundsInference<br/>VectorizeLoops<br/>StorageFlattening"]
```

**`IRVisitor` (analysis)**: Traverses IR without modification. Subclasses override `visit()` methods to analyze specific node types.

**`IRMutator` (transformation)**: Traverses IR and returns modified nodes. The pattern is to call `mutate()` on children, check if they changed with `same_as()`, and return the original or a new node.

Sources: [src/IRVisitor.h](), [src/IRMutator.h](), [src/IRVisitor.cpp](), [src/IRMutator.cpp]()

**IR Utility Operations**

| Utility | File | Purpose |
|---------|------|---------|
| `equal(Expr, Expr)` | `src/IREquality.cpp` | Structural equality testing |
| `expr_match()` | `src/IRMatch.h` | Pattern matching with wildcards |
| `substitute()` | `src/Substitute.cpp` | Variable substitution |
| `operator<<(Expr)` | `src/IRPrinter.cpp` | Human-readable IR printing |
| `IRMatcher::rewriter` | `src/IRMatch.h` | Template-based pattern matching |

Sources: [src/IREquality.cpp](), [src/IRMatch.h:20-73](), [src/Substitute.cpp](), [src/IRPrinter.cpp]()

## IR Construction Operators

The `IROperator.h` header provides C++ operator overloads and helper functions for constructing IR nodes with automatic type coercion.

**IR Construction Functions**
```mermaid
graph LR
    Operators["C++ operators"] --> IRNodes["IR nodes"]
    
    Plus["a + b"] --> Add["Add::make(a, b)"]
    Times["a * b"] --> Mul["Mul::make(a, b)"]
    Less["a < b"] --> LT["LT::make(a, b)"]
    
    Min["min(a, b)"] --> MinNode["Min::make(a, b)"]
    Max["max(a, b)"] --> MaxNode["Max::make(a, b)"]
    Cast["cast&lt;int32_t&gt;(x)"] --> CastNode["Cast::make(Int(32), x)"]
    
    MakeConst["make_const(type, val)"] --> IntImm["IntImm/UIntImm/FloatImm"]
    Select["select(cond, a, b)"] --> SelectNode["Select::make(cond, a, b)"]
```

**Key helper functions:**
- `make_const(Type, value)` - Creates typed constants
- `make_zero(Type)`, `make_one(Type)` - Convenience constructors
- `const_true()`, `const_false()` - Boolean constants
- `is_const(Expr)`, `as_const_int(Expr)` - Constant checking/extraction
- `lossless_cast(Type, Expr)` - Safe narrowing casts

Sources: [src/IROperator.h:23-821](), [src/IROperator.cpp:107-560]()

## Example: IR Transformation

Let's trace how a simple Halide function goes through the optimization pipeline:

```
Func f;
Var x, y;
f(x, y) = x + y;
```

1. **Initial IR**:
```
produce f {
  for y:
    for x:
      f(x, y) = x + y
}
```

2. **After bounds inference**:
```
produce f {
  allocate f[min_x:max_x, min_y:max_y]
  for y = min_y to max_y:
    for x = min_x to max_x:
      f(x, y) = x + y
}
```

3. **After storage flattening**:
```
produce f {
  allocate f[width * height]
  for y = 0 to height-1:
    for x = 0 to width-1:
      f[y * stride + x] = x + y
}
```

4. **After vectorization (if scheduled with `f.vectorize(x, 4)`)**:
```
produce f {
  allocate f[width * height]
  for y = 0 to height-1:
    for x_vec = 0 to (width/4):
      f[y * stride + x_vec*4:4] = 
        ramp(x_vec*4, 1, 4) + broadcast(y, 4)
}
```

Sources: [src/IRPrinter.cpp:219-271](src/IRPrinter.cpp:219-271)

## Conclusion

Halide's IR and optimization system form the core of its ability to generate high-performance code from high-level descriptions. By representing computation in a structured form and applying a series of transformations, Halide can produce code that is both portable and efficient.

Understanding the IR structure and optimization passes is valuable for:
- Debugging performance issues
- Creating effective scheduling strategies
- Extending Halide with new features or target platforms

For more specific details about the IR structure, see [IR Structure](#4.1). For information about individual optimization passes, see the subsequent sections [Simplification Pipeline](#4.2), [Bounds Inference](#4.3), and [Loop Optimization](#4.4).

Sources: [src/IR.h](src/IR.h), [src/Simplify.cpp](src/Simplify.cpp), [src/Bounds.cpp](src/Bounds.cpp), [src/BoundsInference.cpp](src/BoundsInference.cpp), [src/IROperator.h](src/IROperator.h)

---

# Page: IR Node Structure

# IR Node Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CodeGen_C.cpp](src/CodeGen_C.cpp)
- [src/CodeGen_C.h](src/CodeGen_C.h)
- [src/CodeGen_D3D12Compute_Dev.cpp](src/CodeGen_D3D12Compute_Dev.cpp)
- [src/CodeGen_D3D12Compute_Dev.h](src/CodeGen_D3D12Compute_Dev.h)
- [src/CodeGen_GPU_Dev.cpp](src/CodeGen_GPU_Dev.cpp)
- [src/CodeGen_GPU_Dev.h](src/CodeGen_GPU_Dev.h)
- [src/CodeGen_Metal_Dev.cpp](src/CodeGen_Metal_Dev.cpp)
- [src/CodeGen_Metal_Dev.h](src/CodeGen_Metal_Dev.h)
- [src/CodeGen_OpenCL_Dev.cpp](src/CodeGen_OpenCL_Dev.cpp)
- [src/CodeGen_OpenCL_Dev.h](src/CodeGen_OpenCL_Dev.h)
- [src/CodeGen_PTX_Dev.h](src/CodeGen_PTX_Dev.h)
- [src/CodeGen_Vulkan_Dev.cpp](src/CodeGen_Vulkan_Dev.cpp)
- [src/CodeGen_WebGPU_Dev.cpp](src/CodeGen_WebGPU_Dev.cpp)
- [src/FuseGPUThreadLoops.cpp](src/FuseGPUThreadLoops.cpp)
- [src/IR.cpp](src/IR.cpp)
- [src/IR.h](src/IR.h)
- [src/IROperator.cpp](src/IROperator.cpp)
- [src/IROperator.h](src/IROperator.h)
- [src/IRPrinter.cpp](src/IRPrinter.cpp)
- [src/IRPrinter.h](src/IRPrinter.h)
- [src/runtime/ptx_dev.ll](src/runtime/ptx_dev.ll)
- [test/correctness/metal_precompiled_shaders.cpp](test/correctness/metal_precompiled_shaders.cpp)
- [test/correctness/vector_shuffle.cpp](test/correctness/vector_shuffle.cpp)

</details>



Halide's Intermediate Representation (IR) is a tree-based structure consisting of two fundamental node categories: expressions (`Expr`) and statements (`Stmt`). Each node type has specific fields and semantics. The IR is defined primarily in [src/IR.h]() with implementations in [src/IR.cpp]().

## IR Node Categories

The IR consists of two main node types:

| Category | Purpose | Base Class | Wrapper Type |
|----------|---------|------------|--------------|
| Expression | Computations producing typed values | `ExprNode<T>` | `Expr` |
| Statement | Actions and control flow | `StmtNode<T>` | `Stmt` |

Both `Expr` and `Stmt` are reference-counted smart pointers to the actual node objects. Every expression node has a `Type` field indicating the type of value it produces.

Sources: [src/IR.h:1-40](), [src/Expr.h:1-50]()

## Expr Node Types

Expression nodes represent computations that produce values. Each node type is a struct inheriting from `ExprNode<T>` and provides a static `make()` function for construction.

### Immediate Value Nodes

| Node Type | Fields | Purpose |
|-----------|--------|---------|
| `IntImm` | `int64_t value` | Signed integer constant |
| `UIntImm` | `uint64_t value` | Unsigned integer constant |
| `FloatImm` | `double value` | Floating-point constant |
| `StringImm` | `std::string value` | String literal constant |

### Arithmetic Operation Nodes

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `Add` | `Expr a, b` | Addition: `a + b` | [src/IR.h:66-72]() |
| `Sub` | `Expr a, b` | Subtraction: `a - b` | [src/IR.h:75-81]() |
| `Mul` | `Expr a, b` | Multiplication: `a * b` | [src/IR.h:84-90]() |
| `Div` | `Expr a, b` | Division: `a / b` (Euclidean) | [src/IR.h:93-99]() |
| `Mod` | `Expr a, b` | Modulo: `a % b` (always non-negative) | [src/IR.h:104-110]() |
| `Min` | `Expr a, b` | Minimum of two values | [src/IR.h:113-119]() |
| `Max` | `Expr a, b` | Maximum of two values | [src/IR.h:122-128]() |

### Comparison Operation Nodes

| Node Type | Fields | Purpose | Result Type |
|-----------|--------|---------|-------------|
| `EQ` | `Expr a, b` | Equality: `a == b` | `Bool(lanes)` |
| `NE` | `Expr a, b` | Inequality: `a != b` | `Bool(lanes)` |
| `LT` | `Expr a, b` | Less than: `a < b` | `Bool(lanes)` |
| `LE` | `Expr a, b` | Less or equal: `a <= b` | `Bool(lanes)` |
| `GT` | `Expr a, b` | Greater than: `a > b` | `Bool(lanes)` |
| `GE` | `Expr a, b` | Greater or equal: `a >= b` | `Bool(lanes)` |

### Logical Operation Nodes

| Node Type | Fields | Purpose |
|-----------|--------|---------|
| `And` | `Expr a, b` | Logical AND |
| `Or` | `Expr a, b` | Logical OR |
| `Not` | `Expr a` | Logical NOT |

### Type Conversion Nodes

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `Cast` | `Expr value` | Type cast with potential value change | [src/IR.h:40-53]() |
| `Reinterpret` | `Expr value` | Reinterpret bits without changing them | [src/IR.h:57-63]() |

### Control Flow and Selection Nodes

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `Select` | `Expr condition, true_value, false_value` | Ternary operator: `condition ? true_value : false_value` | [src/IR.h:214-220]() |

### Memory Access Nodes

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `Load` | `std::string name`<br>`Expr index`<br>`Expr predicate`<br>`Buffer<> image`<br>`Parameter param`<br>`ModulusRemainder alignment` | Load from memory buffer | [src/IR.h:227-250]() |
| `Call` | `std::string name`<br>`std::vector<Expr> args`<br>`CallType call_type` | Function call or intrinsic | [src/IR.h:500-850]() |

### Vector Construction Nodes

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `Ramp` | `Expr base`<br>`Expr stride`<br>`int lanes` | Vector with strided elements: `{base, base+stride, base+2*stride, ...}` | [src/IR.h:257-264]() |
| `Broadcast` | `Expr value`<br>`int lanes` | Vector with replicated value: `{value, value, value, ...}` | [src/IR.h:269-276]() |
| `Shuffle` | `std::vector<Expr> vectors`<br>`std::vector<int> indices` | Arbitrary vector shuffle/swizzle | [src/IR.h:850+]() |

### Variable Binding Nodes

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `Let` | `std::string name`<br>`Expr value`<br>`Expr body` | Introduce named variable: within `body`, `name` refers to `value` | [src/IR.h:281-288]() |
| `Variable` | `std::string name` | Reference to a variable | [src/Expr.h]() |

Sources: [src/IR.h:40-289](), [src/IR.cpp:13-303]()

## Stmt Node Types

Statement nodes represent actions and control flow. Each statement node inherits from `StmtNode<T>` and provides a static `make()` function.

### Variable Binding Statement

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `LetStmt` | `std::string name`<br>`Expr value`<br>`Stmt body` | Introduce named variable for use in `body` | [src/IR.h:292-300]() |

### Memory Management Statements

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `Allocate` | `std::string name`<br>`Type type`<br>`MemoryType memory_type`<br>`std::vector<Expr> extents`<br>`Expr condition`<br>`Stmt body`<br>`Expr new_expr`<br>`std::string free_function`<br>`int padding` | Allocate buffer memory | [src/IR.h:381-420]() |
| `Free` | `std::string name` | Free allocated buffer | [src/IR.h:423-429]() |
| `Realize` | `std::string name`<br>`std::vector<Type> types`<br>`MemoryType memory_type`<br>`Region bounds`<br>`Expr condition`<br>`Stmt body` | Allocate multi-dimensional storage for a function | [src/IR.h:437-448]() |

### Memory Access Statements

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `Store` | `std::string name`<br>`Expr value`<br>`Expr index`<br>`Parameter param`<br>`Expr predicate`<br>`ModulusRemainder alignment` | Store value to buffer | [src/IR.h:343-357]() |
| `Provide` | `std::string name`<br>`std::vector<Expr> values`<br>`std::vector<Expr> args`<br>`Expr predicate` | Multi-dimensional store (gets lowered to Store) | [src/IR.h:364-373]() |

### Control Flow Statements

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `For` | `std::string name`<br>`Expr min, max`<br>`ForType for_type`<br>`Partition partition_policy`<br>`DeviceAPI device_api`<br>`Stmt body` | Loop from `min` to `max` exclusive | [src/IR.h:700-750]() |
| `IfThenElse` | `Expr condition`<br>`Stmt then_case`<br>`Stmt else_case` | Conditional execution | [src/IR.h:476-483]() |
| `Block` | `Stmt first`<br>`Stmt rest` | Sequential execution (linked list of statements) | [src/IR.h:452-462]() |
| `Fork` | `Stmt first`<br>`Stmt rest` | Parallel execution | [src/IR.h:467-473]() |

### Annotation Statements

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `AssertStmt` | `Expr condition`<br>`Expr message` | Runtime assertion; error if condition is false | [src/IR.h:304-312]() |
| `ProducerConsumer` | `std::string name`<br>`bool is_producer`<br>`Stmt body` | Mark production or consumption phase of a function | [src/IR.h:325-336]() |
| `Evaluate` | `Expr value` | Evaluate expression for side effects | [src/IR.h:486-492]() |
| `Acquire` | `Expr semaphore`<br>`Expr count`<br>`Stmt body` | Acquire semaphore for synchronization | [src/IR.h:750+]() |
| `Atomic` | `std::string name`<br>`Expr index`<br>`Expr value` | Atomic memory operation | [src/IR.h:850+]() |

Sources: [src/IR.h:292-850](), [src/IR.cpp:305-771]()
</thinking>

## Stmt Node Types

Statement nodes represent actions and control flow. Each statement node inherits from `StmtNode<T>` and provides a static `make()` function.

### Variable Binding Statement

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `LetStmt` | `std::string name`<br>`Expr value`<br>`Stmt body` | Introduce named variable for use in `body` | [src/IR.h:292-300]() |

### Memory Management Statements

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `Allocate` | `std::string name`<br>`Type type`<br>`MemoryType memory_type`<br>`std::vector<Expr> extents`<br>`Expr condition`<br>`Stmt body`<br>`Expr new_expr`<br>`std::string free_function`<br>`int padding` | Allocate buffer memory | [src/IR.h:381-420]() |
| `Free` | `std::string name` | Free allocated buffer | [src/IR.h:423-429]() |
| `Realize` | `std::string name`<br>`std::vector<Type> types`<br>`MemoryType memory_type`<br>`Region bounds`<br>`Expr condition`<br>`Stmt body` | Allocate multi-dimensional storage for a function | [src/IR.h:437-448]() |

### Memory Access Statements

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `Store` | `std::string name`<br>`Expr value`<br>`Expr index`<br>`Parameter param`<br>`Expr predicate`<br>`ModulusRemainder alignment` | Store value to buffer | [src/IR.h:343-357]() |
| `Provide` | `std::string name`<br>`std::vector<Expr> values`<br>`std::vector<Expr> args`<br>`Expr predicate` | Multi-dimensional store (gets lowered to Store) | [src/IR.h:364-373]() |

### Control Flow Statements

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `For` | `std::string name`<br>`Expr min, max`<br>`ForType for_type`<br>`Partition partition_policy`<br>`DeviceAPI device_api`<br>`Stmt body` | Loop from `min` to `max` exclusive | [src/IR.h:700-750]() |
| `IfThenElse` | `Expr condition`<br>`Stmt then_case`<br>`Stmt else_case` | Conditional execution | [src/IR.h:476-483]() |
| `Block` | `Stmt first`<br>`Stmt rest` | Sequential execution (linked list of statements) | [src/IR.h:452-462]() |
| `Fork` | `Stmt first`<br>`Stmt rest` | Parallel execution | [src/IR.h:467-473]() |

### Annotation Statements

| Node Type | Fields | Purpose | Line Reference |
|-----------|--------|---------|----------------|
| `AssertStmt` | `Expr condition`<br>`Expr message` | Runtime assertion; error if condition is false | [src/IR.h:304-312]() |
| `ProducerConsumer` | `std::string name`<br>`bool is_producer`<br>`Stmt body` | Mark production or consumption phase of a function | [src/IR.h:325-336]() |
| `Evaluate` | `Expr value` | Evaluate expression for side effects | [src/IR.h:486-492]() |
| `Acquire` | `Expr semaphore`<br>`Expr count`<br>`Stmt body` | Acquire semaphore for synchronization | [src/IR.h:750+]() |
| `Atomic` | (various fields) | Atomic memory operation | [src/IR.h:850+]() |

Sources: [src/IR.h:292-850](), [src/IR.cpp:305-771]()

## Statement Nodes

Statement nodes (`Stmt`) represent actions and control flow. They include:

### Variable Bindings
- **LetStmt**: Defines a variable with a value for use within a statement body

### Control Flow
- **IfThenElse**: Conditional execution
- **For**: Loop constructs (with different types: Serial, Parallel, Vectorized, etc.)
- **AssertStmt**: Runtime assertion

### Memory Management
- **Allocate**: Memory allocation
- **Free**: Memory deallocation
- **Store**: Store a value to memory
- **Provide**: Multi-dimensional store operation

### Structural Elements
- **Block**: Sequential execution of statements
- **Fork**: Parallel execution of statements
- **ProducerConsumer**: Marks the boundary between producing and consuming a function
- **Realize**: Creates storage for a function

Sources: [src/IR.h:282-496](), [src/IR.cpp:305-771]()

## Node Construction

IR nodes are constructed using static `make()` functions, never via direct constructor calls. These functions perform validation and return an `Expr` or `Stmt` handle.

**Example: Constructing an Add node**
```cpp
// From src/IR.cpp:39-49
Expr Add::make(Expr a, Expr b) {
    internal_assert(a.defined()) << "Add of undefined\n";
    internal_assert(b.defined()) << "Add of undefined\n";
    internal_assert(a.type() == b.type()) << "Add of mismatched types\n";

    Add *node = new Add;
    node->type = a.type();
    node->a = std::move(a);
    node->b = std::move(b);
    return node;
}
```

The `make()` functions enforce invariants:
- Arguments must be defined
- Types must match where required
- Vector widths must be compatible

**IR Node Tree Example**

For the expression `(x + 3) * y`, the IR tree structure is:

```mermaid
graph TD
    Mul["Mul<br/>type: Int(32)"]
    Add["Add<br/>type: Int(32)"]
    VarX["Variable<br/>name: x<br/>type: Int(32)"]
    Imm3["IntImm<br/>value: 3<br/>type: Int(32)"]
    VarY["Variable<br/>name: y<br/>type: Int(32)"]
    
    Mul --> Add
    Mul --> VarY
    Add --> VarX
    Add --> Imm3
```

Sources: [src/IR.cpp:13-771](), [src/IR.h:40-500]()

## Type Information in IR Nodes

Every `Expr` node has a `Type` field specifying:

| Component | Purpose | Values |
|-----------|---------|--------|
| `code` | Type category | `Int`, `UInt`, `Float`, `Handle`, `BFloat` |
| `bits` | Bit width | 1, 8, 16, 32, 64 |
| `lanes` | Vector width | 1 for scalars, >1 for vectors |

Types are printed in formats like `int32`, `float32x4`, `uint8x16`. The `Type` class provides query methods: `is_int()`, `is_uint()`, `is_float()`, `is_bool()`, `is_vector()`, `is_scalar()`.

Sources: [src/Type.h](), [src/IRPrinter.cpp:31-57]()

## IR Traversal: Visitor and Mutator Patterns

Halide provides two base classes for traversing and transforming IR.

### IRVisitor Pattern

`IRVisitor` provides read-only traversal. Subclasses override `visit()` methods for specific node types.

**IRVisitor class hierarchy:**

```mermaid
graph TD
    IRVisitor["IRVisitor<br/>virtual visit() methods"]
    IRGraphVisitor["IRGraphVisitor<br/>+ visited set for DAG traversal"]
    CustomVisitors["Custom visitors:<br/>ExtractBlockSize<br/>IsBufferConstant<br/>ExprIsPure<br/>etc."]
    
    IRVisitor --> IRGraphVisitor
    IRVisitor --> CustomVisitors
```

**Example visitor usage:**
```cpp
// Simplified from src/CodeGen_C.cpp
class TypeInfoGatherer : public IRGraphVisitor {
    void visit(const For *op) override {
        for_types_used.insert(op->for_type);
        IRGraphVisitor::visit(op);
    }
    
    void visit(const Cast *op) override {
        include_type(op->type);
        IRGraphVisitor::visit(op);
    }
public:
    std::set<Type> vector_types_used;
};
```

Sources: [src/IRVisitor.h](), [src/CodeGen_C.cpp:93-186](), [src/FuseGPUThreadLoops.cpp:33-123]()

### IRMutator Pattern

`IRMutator` enables IR transformation by creating new nodes. The base implementation recursively mutates child nodes and rebuilds parent nodes.

**IRMutator class hierarchy:**

```mermaid
graph TD
    IRMutator["IRMutator<br/>virtual visit() methods return new nodes"]
    IRGraphMutator["IRGraphMutator<br/>+ replacement maps for shared nodes"]
    CustomMutators["Custom mutators:<br/>Simplify<br/>VectorizeLoops<br/>StorageFlattening<br/>etc."]
    
    IRMutator --> IRGraphMutator
    IRMutator --> CustomMutators
```

**Example mutator pattern:**
```cpp
// Pattern from various mutators
class MyMutator : public IRMutator {
    using IRMutator::visit;
    
    Expr visit(const Add *op) override {
        Expr a = mutate(op->a);
        Expr b = mutate(op->b);
        
        // Optimization: transform 0 + x to x
        if (is_const_zero(a)) return b;
        if (is_const_zero(b)) return a;
        
        // Rebuild node if changed
        if (a.same_as(op->a) && b.same_as(op->b)) {
            return op;
        }
        return Add::make(a, b);
    }
};
```

The `.same_as()` method checks pointer equality to avoid unnecessary node creation. This is a key optimization in Halide's mutator implementations.

Sources: [src/IRMutator.h](), [src/IRMutator.cpp](), [src/Simplify.cpp:378-500]()

## Common IR Operations

Several key operations frequently performed on Halide's IR include:

### IR Equality Testing
The `equal` function determines if two IR nodes are structurally identical:

```cpp
bool equal(const Expr &a, const Expr &b);
bool equal(const Stmt &a, const Stmt &b);
```

Sources: [src/IREquality.h:13-34](), [src/IREquality.cpp:7-27]()

### IR Pattern Matching
The `expr_match` function matches an expression against a pattern with wildcards:

```cpp
bool expr_match(const Expr &pattern, const Expr &expr, std::vector<Expr> &matches);
```

Halide also provides a more sophisticated template-based pattern matching system in `IRMatch`.

Sources: [src/IRMatch.h:20-37](), [src/IRMatch.cpp:18-52]()

### Common Subexpression Elimination (CSE)
The `common_subexpression_elimination` function identifies and extracts duplicate expressions:

```cpp
Expr common_subexpression_elimination(const Expr &e);
Stmt common_subexpression_elimination(const Stmt &s);
```

Sources: [src/CSE.h:8-29](), [src/CSE.cpp:20-70]()

### Simplification
The `simplify` function performs algebraic simplifications and constant folding:

```cpp
Expr simplify(const Expr &e);
Stmt simplify(const Stmt &s);
```

Sources: [src/Simplify.cpp:378-408]()

### Substitution
The `substitute` function replaces variables with expressions:

```cpp
Expr substitute(const std::string &name, const Expr &replacement, const Expr &expr);
Stmt substitute(const std::string &name, const Expr &replacement, const Stmt &stmt);
```

Sources: [src/Substitute.h:9-28](), [src/Substitute.cpp:1-7]()

## IR Construction Example

Here's an example of how the IR is constructed for a simple Halide expression `x + y`:

```mermaid
graph TD
    Add["Add
    type: Int(32)"]
    Var1["Variable 'x'
    type: Int(32)"]
    Var2["Variable 'y'
    type: Int(32)"]
    Add --> Var1
    Add --> Var2
```

For more complex expressions and statements, the IR forms a tree or directed acyclic graph (for shared subexpressions).

Sources: [src/IRPrinter.cpp:220-271]()

## IR and Memory Model

Halide's IR includes specific nodes to represent memory operations:

```mermaid
graph TD
    subgraph "Memory Operations"
        Allocate["Allocate
        name, type, extents"]
        Free["Free
        name"]
        Realize["Realize
        name, types, bounds"]
        Load["Load
        name, index"]
        Store["Store
        name, value, index"]
    end
    
    Allocate --> Free
    Realize --> Load
    Realize --> Store
```

- **Allocate/Free**: Create and destroy temporary buffers
- **Realize**: Create storage for a function over a region
- **Load/Store**: Read from and write to memory locations

Sources: [src/IR.h:217-240](), [src/IR.h:333-367](), [src/IR.h:371-442]()

## Conclusion

Halide's IR provides a robust representation for programs throughout the compilation process. The class hierarchy, together with visitor and mutator patterns, enables a wide range of analyses and transformations. This IR is the foundation on which Halide builds its powerful scheduling and optimization capabilities.

The IR starts with high-level representations close to the user's algorithm specification and, through a series of transformations, becomes progressively lower-level until it can be translated to target-specific code.

Sources: [src/IR.h](), [src/IROperator.h](), [src/IRMutator.h](), [src/IRVisitor.h]()

---

# Page: Simplification Pipeline

# Simplification Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Expr.h](src/Expr.h)
- [src/IRMatch.cpp](src/IRMatch.cpp)
- [src/IRMatch.h](src/IRMatch.h)
- [src/Simplify.cpp](src/Simplify.cpp)
- [src/Simplify_Add.cpp](src/Simplify_Add.cpp)
- [src/Simplify_And.cpp](src/Simplify_And.cpp)
- [src/Simplify_Call.cpp](src/Simplify_Call.cpp)
- [src/Simplify_Div.cpp](src/Simplify_Div.cpp)
- [src/Simplify_EQ.cpp](src/Simplify_EQ.cpp)
- [src/Simplify_LT.cpp](src/Simplify_LT.cpp)
- [src/Simplify_Max.cpp](src/Simplify_Max.cpp)
- [src/Simplify_Min.cpp](src/Simplify_Min.cpp)
- [src/Simplify_Mod.cpp](src/Simplify_Mod.cpp)
- [src/Simplify_Mul.cpp](src/Simplify_Mul.cpp)
- [src/Simplify_Or.cpp](src/Simplify_Or.cpp)
- [src/Simplify_Select.cpp](src/Simplify_Select.cpp)
- [src/Simplify_Sub.cpp](src/Simplify_Sub.cpp)
- [test/correctness/simplify.cpp](test/correctness/simplify.cpp)

</details>



## Purpose and Scope

The Simplification Pipeline is a critical IR optimization pass that transforms Halide expressions into simpler, more efficient forms through **pattern matching** and **algebraic rewrites**. It operates on individual `Expr` and `Stmt` nodes, applying hundreds of rewrite rules that exploit mathematical identities, bounds information, alignment constraints, and contextual facts to eliminate redundant operations and fold constants.

This document covers the `Simplify` pass infrastructure, including `IRMatcher` pattern matching, `ExprInfo` bounds/alignment tracking, `ScopedFact` contextual reasoning, and the rewrite rule organization. For the broader lowering pipeline that calls simplification, see [Lowering Pipeline Overview](#4.1). For IR node structure, see [IR Node Structure](#5.1).

---

## Simplification Architecture

```mermaid
graph TD
    Entry["simplify(Expr/Stmt)"] --> Constructor["Simplify Constructor"]
    Constructor --> InitBounds["Initialize bounds_and_alignment_info<br/>from Scope&lt;Interval&gt;"]
    Constructor --> InitAlign["Initialize from<br/>Scope&lt;ModulusRemainder&gt;"]
    
    Entry --> Mutate["IRMutator::mutate()"]
    Mutate --> VisitNode["visit(const NodeType*, ExprInfo*)"]
    
    VisitNode --> MutateChildren["Mutate child expressions<br/>Collect ExprInfo"]
    MutateChildren --> CalcInfo["Calculate bounds, alignment<br/>from children"]
    
    CalcInfo --> Rewrite["IRMatcher::rewriter()"]
    Rewrite --> MatchPatterns["Try pattern match rules"]
    MatchPatterns --> Success{Match?}
    
    Success -->|Yes| RemutateResult["Recursively simplify result"]
    Success -->|No| ReturnNode["Return node (possibly with<br/>updated children)"]
    
    RemutateResult --> UpdateInfo["Update ExprInfo"]
    ReturnNode --> UpdateInfo
    UpdateInfo --> Return["Return simplified Expr"]
    
    VisitNode -.Uses.-> ExprInfo["ExprInfo<br/>- bounds: ConstantInterval<br/>- alignment: ModulusRemainder<br/>- bits_known"]
    VisitNode -.Uses.-> ScopedFact["ScopedFact<br/>- truths/falsehoods<br/>- var_info replacements<br/>- bounds_and_alignment_info"]
    
    style Entry fill:#e1f5ff
    style ExprInfo fill:#ffe1e1
    style ScopedFact fill:#e1ffe1
```

**Sources:** [src/Simplify.cpp:363-395](), [src/Simplify.cpp:18-52]()

---

## Core Data Structures

### ExprInfo: Bounds and Alignment Tracking

`ExprInfo` tracks three types of information about expressions to enable simplifications:

| Field | Type | Purpose |
|-------|------|---------|
| `bounds` | `ConstantInterval` | Min/max integer bounds (e.g., `[5, 10]`) |
| `alignment` | `ModulusRemainder` | Alignment constraints (e.g., `8n + 4`) |
| `bits_known` | `BitsKnown` struct | Known bit patterns for bitwise ops |

```mermaid
graph LR
    ExprInfo["ExprInfo"] --> Bounds["bounds: ConstantInterval<br/>min_defined, max_defined<br/>min, max"]
    ExprInfo --> Alignment["alignment: ModulusRemainder<br/>modulus, remainder"]
    ExprInfo --> BitsKnown["BitsKnown<br/>mask, value"]
    
    Bounds --> CalcBounds["Calculated via operator overloads<br/>+, -, *, /, min, max, etc."]
    Alignment --> CalcAlign["Calculated via arithmetic<br/>preserves alignment properties"]
    BitsKnown --> CalcBits["to_bits_known() / from_bits_known()<br/>converts between representations"]
    
    CalcBounds -.Example.-> Ex1["[3,7] + [10,20] = [13,27]"]
    CalcAlign -.Example.-> Ex2["(4n+2) * 2 = (8n+4)"]
    CalcBits -.Example.-> Ex3["mask=0xFF00, value=0x1200<br/>= high byte is 0x12"]
```

**Key Methods:**
- `ExprInfo::cast_to(Type)` - Adjusts bounds for type overflow semantics [src/Simplify.cpp:486-633]()
- `ExprInfo::trim_bounds_using_alignment()` - Tightens bounds based on alignment [src/Simplify.cpp:486-633]()
- `to_bits_known()` / `from_bits_known()` - Convert between bounds/alignment and bit patterns [src/Simplify.cpp:486-633]()

**Sources:** [src/Simplify.cpp:486-633]()

---

### ScopedFact: Contextual Reasoning

`ScopedFact` manages contextual knowledge gained from conditional expressions (e.g., inside an `if` statement, we know the condition is true).

```mermaid
graph TD
    ScopedFact["ScopedFact"] --> LearnTrue["learn_true(Expr fact)"]
    ScopedFact --> LearnFalse["learn_false(Expr fact)"]
    
    LearnTrue --> ParseTrue["Parse fact structure"]
    ParseTrue --> VarReplace["Variable → Constant<br/>e.g., x == 5 → replace x with 5"]
    ParseTrue --> Bounds["Variable → Bounds<br/>e.g., x < 10 → x.max = 9"]
    ParseTrue --> AlignInfo["Variable → Alignment<br/>e.g., x % 8 == 3 → mod=8, rem=3"]
    ParseTrue --> Truths["Add to truths set<br/>for later lookup"]
    
    LearnFalse --> ParseFalse["Parse negated fact"]
    ParseFalse --> NegBounds["Negated bounds<br/>e.g., !(x < 10) → x.min = 10"]
    ParseFalse --> Falsehoods["Add to falsehoods set"]
    
    VarReplace --> VarInfoPush["var_info.push(name, VarInfo)"]
    Bounds --> BoundsPush["bounds_and_alignment_info.push()"]
    
    Destructor["~ScopedFact()"] --> PopVars["Pop all var_info entries"]
    Destructor --> PopBounds["Pop all bounds entries"]
    Destructor --> RemoveTruths["Remove truths/falsehoods"]
    
    style VarReplace fill:#ffe1e1
    style Bounds fill:#e1ffe1
```

**Example Usage:**
```cpp
// In visit(const Select *op, ...)
{
    auto true_fact = scoped_truth(op->condition);
    Expr true_value = mutate(op->true_value, ...);
    // Here, any variables constrained by op->condition 
    // have refined bounds/replacements
}
{
    auto false_fact = scoped_falsehood(op->condition);
    Expr false_value = mutate(op->false_value, ...);
}
```

**Sources:** [src/Simplify.cpp:89-154](), [src/Simplify.cpp:156-174](), [src/Simplify.cpp:176-320](), [src/Simplify.cpp:348-361]()

---

## IRMatcher: Template-Based Pattern Matching

`IRMatcher` provides a compile-time pattern matching DSL for writing rewrite rules with minimal runtime overhead.

### Pattern Elements

```mermaid
graph TD
    Patterns["Pattern Elements"] --> WildCards["Wildcards"]
    Patterns --> Literals["Literals"]
    Patterns --> Operators["Operators"]
    
    WildCards --> WildExpr["Wild&lt;i&gt;<br/>Matches any Expr<br/>Binds to state.bindings[i]"]
    WildCards --> WildConst["WildConst&lt;i&gt;<br/>Matches any constant<br/>Binds to state.bound_const[i]"]
    WildCards --> WildConstInt["WildConstInt&lt;i&gt;<br/>WildConstUInt&lt;i&gt;<br/>WildConstFloat&lt;i&gt;"]
    
    Literals --> IntLit["IntLiteral{value}<br/>Matches specific constant"]
    Literals --> SpecExpr["SpecificExpr{expr}<br/>Matches specific expression"]
    
    Operators --> BinOp["BinOp&lt;Add, A, B&gt;<br/>BinOp&lt;Mul, A, B&gt;<br/>etc."]
    Operators --> CmpOp["CmpOp&lt;LT, A, B&gt;<br/>CmpOp&lt;EQ, A, B&gt;<br/>etc."]
    
    style WildExpr fill:#e1f5ff
    style WildConst fill:#ffe1e1
```

**Key Template Parameters:**
- **`binds` bitmask** - Tracks which wildcards are bound (e.g., `binds = (1 << 0) | (1 << 1)` means wildcards 0 and 1)
- **`min_node_type` / `max_node_type`** - Constrain matched node types for efficiency
- **`canonical`** - Whether pattern respects canonical form (for commutative ops)
- **`foldable`** - Whether pattern can constant-fold at match time

**Sources:** [src/IRMatch.h:72-157](), [src/IRMatch.h:222-286](), [src/IRMatch.h:453-478]()

### Rewriter Pattern Matching Flow

```mermaid
sequenceDiagram
    participant Code as Simplify::visit()
    participant Rewriter as IRMatcher::rewriter
    participant Pattern as Pattern&lt;T&gt;
    participant State as MatcherState
    
    Code->>Rewriter: rewriter(pattern, type)
    Code->>Rewriter: rewrite(rule, result)
    Rewriter->>State: Initialize bindings[]
    Rewriter->>Pattern: match&lt;bound=0&gt;(expr, state)
    
    alt Pattern matches
        Pattern->>State: Set bindings, bound_const
        Pattern-->>Rewriter: true
        Rewriter->>Pattern: make(state, type_hint)
        Pattern->>State: Get bindings
        Pattern-->>Rewriter: Constructed result
        Rewriter->>Code: return true, set rewrite.result
        Code->>Code: mutate(rewrite.result)
    else Pattern doesn't match
        Pattern-->>Rewriter: false
        Rewriter-->>Code: return false
        Code->>Code: Try next rule
    end
```

**Example Rewrite Rules:**
```cpp
// From Simplify_Add.cpp
auto rewrite = IRMatcher::rewriter(IRMatcher::add(a, b), op->type);

if (rewrite(x + 0, x) ||
    rewrite(c0 + c1, fold(c0 + c1)) ||
    rewrite(x + x, x * 2) ||
    rewrite(ramp(x, y, c0) + broadcast(z, c0), ramp(x + z, y, c0))) {
    return mutate(rewrite.result, info);
}
```

**Sources:** [src/IRMatch.h:606-718](), [src/Simplify_Add.cpp:24-31]()

---

## Rewrite Rule Organization

Rewrite rules are organized by IR node type in separate files, each handling one operator:

| File | Node Type | Example Rules |
|------|-----------|---------------|
| `Simplify_Add.cpp` | `Add` | `x + 0 → x`, `x + x → x * 2` |
| `Simplify_Sub.cpp` | `Sub` | `x - 0 → x`, `x - x → 0` |
| `Simplify_Mul.cpp` | `Mul` | `x * 1 → x`, `x * 0 → 0` |
| `Simplify_Div.cpp` | `Div` | `x / 1 → x`, `0 / x → 0` |
| `Simplify_Mod.cpp` | `Mod` | `x % 1 → 0`, `x % x → 0` |
| `Simplify_Min.cpp` | `Min` | `min(x, x) → x`, bounds-based elimination |
| `Simplify_Max.cpp` | `Max` | `max(x, x) → x`, bounds-based elimination |
| `Simplify_Select.cpp` | `Select` | `select(true, x, y) → x` |
| `Simplify_LT.cpp` | `LT` | `x < x → false`, bounds-based proof |
| `Simplify_EQ.cpp` | `EQ` | `x == x → true`, alignment-based proof |
| `Simplify_And.cpp` | `And` | `x && true → x`, `x && !x → false` |
| `Simplify_Call.cpp` | `Call` | Intrinsic-specific rules |

### Rule Application Strategy

```mermaid
graph TD
    Visit["visit(const NodeType *op, ExprInfo *info)"] --> MutateArgs["Mutate arguments<br/>Collect ExprInfo for each"]
    
    MutateArgs --> CalcInfo["Calculate output ExprInfo<br/>bounds = f(arg_bounds)<br/>alignment = f(arg_alignment)"]
    
    CalcInfo --> CheckBounds{Bounds prove<br/>constant?}
    CheckBounds -->|Yes| ReturnConst["Return constant"]
    CheckBounds -->|No| TryRewrites
    
    TryRewrites["Try rewrite rules"] --> FastRules["Fast rules<br/>(no conditions)"]
    FastRules --> CheckMatch1{Match?}
    CheckMatch1 -->|Yes| Remutate["Recursively simplify result"]
    CheckMatch1 -->|No| ConditionalRules
    
    ConditionalRules["Conditional rules<br/>(with predicates)"] --> EvalCondition["Evaluate conditions<br/>using bounds, alignment"]
    EvalCondition --> CheckMatch2{Match?}
    CheckMatch2 -->|Yes| Remutate
    CheckMatch2 -->|No| CheckUnchanged
    
    CheckUnchanged{Args changed?} -->|Yes| MakeNew["Construct new node"]
    CheckUnchanged -->|No| ReturnOrig["Return original node"]
    
    Remutate --> UpdateInfo["Update ExprInfo if needed"]
    MakeNew --> UpdateInfo
    ReturnOrig --> UpdateInfo
    UpdateInfo --> Return["Return Expr"]
    
    style ReturnConst fill:#e1ffe1
    style Remutate fill:#ffe1e1
```

**Sources:** [src/Simplify_Add.cpp:6-200](), [src/Simplify_Div.cpp:6-152]()

---

## Pattern Matching Macros and Helpers

### EVAL_IN_LAMBDA Macro

The `EVAL_IN_LAMBDA` macro (defined in `Simplify_Internal.h`) wraps rewrite rules to enable lazy evaluation of fold operations:

```cpp
#define EVAL_IN_LAMBDA [&]() { return /* rule */ ; }()
```

This allows rules like:
```cpp
rewrite(c0 + c1, fold(c0 + c1))
```

where `fold(c0 + c1)` only executes if the pattern matches.

### Pattern Wildcards Convention

```mermaid
graph LR
    Vars["Pattern Variables"] --> x["x, y, z, w, u, v<br/>Wild&lt;0-5&gt;<br/>Match any Expr"]
    Vars --> c["c0, c1, c2, c3<br/>WildConstInt&lt;0-3&gt;<br/>Match integer constants"]
    Vars --> Lanes["lanes<br/>Current lane count"]
    
    x -.Example.-> Ex1["x + y matches (a*3) + (b/2)"]
    c -.Example.-> Ex2["x + c0 matches (a*3) + 17"]
```

**Sources:** [src/IRMatch.h:74](), [src/Simplify_Add.cpp:24-192]()

---

## Simplification Pass Integration

```mermaid
graph TD
    LoweringPass["Lowering Pipeline"] --> CallSimplify["Call simplify(stmt)"]
    
    CallSimplify --> CreateSimplify["Create Simplify mutator<br/>with bounds/alignment scopes"]
    CreateSimplify --> MutateStmt["mutate(stmt)"]
    
    MutateStmt --> VisitNodes["Visit each IR node"]
    VisitNodes --> StmtNodes["Statement nodes<br/>(For, IfThenElse, etc.)"]
    VisitNodes --> ExprNodes["Expression nodes<br/>(Add, Mul, etc.)"]
    
    StmtNodes --> SimplifyExprs["Simplify embedded Exprs"]
    SimplifyExprs --> CheckFacts["Use ScopedFact for<br/>conditional contexts"]
    
    ExprNodes --> ApplyRules["Apply rewrite rules"]
    ApplyRules --> PropagateBounds["Propagate ExprInfo"]
    
    PropagateBounds --> Result["Simplified Stmt"]
    
    SubPass["Other Passes"] -.can call.-> SimplifyExprsUtil["simplify_exprs(stmt)<br/>Simplifies Exprs without<br/>full Stmt recursion"]
    
    style CreateSimplify fill:#e1f5ff
    style ApplyRules fill:#ffe1e1
```

**Entry Points:**
- `simplify(Expr, bounds, alignment, assumptions)` - Simplify a single expression [src/Simplify.cpp:363-378]()
- `simplify(Stmt, bounds, alignment, assumptions)` - Simplify a statement [src/Simplify.cpp:380-395]()
- `simplify_exprs(Stmt)` - Simplify only expressions within a statement [src/Simplify.cpp:405-407]()
- `can_prove(Expr, bounds)` - Attempt to prove an expression is true [src/Simplify.cpp:409-484]()

**Sources:** [src/Simplify.cpp:363-407]()

---

## Example: Division Simplification

Let's trace how `(x * 8 + 4) / 4` simplifies to `x * 2 + 1`:

```mermaid
sequenceDiagram
    participant V as visit(Div*)
    participant M as mutate children
    participant R as rewriter
    participant E as ExprInfo
    
    V->>M: mutate((x*8+4), &a_info)
    M->>E: Calculate a_info.alignment = (4, 4)
    M-->>V: a = x*8+4, a_info
    
    V->>M: mutate(4, &b_info)
    M-->>V: b = 4
    
    V->>E: Calculate bounds, alignment
    E-->>V: info.alignment = (4,4) / (4,0) = (1,1)
    
    V->>R: rewrite((x*8+4)/4)
    R->>R: Match pattern (x*c0 + c1)/c2
    R->>R: Check c0=8, c1=4, c2=4
    R->>R: c0 % c2 == 0 ✓ (8 % 4 == 0)
    R->>R: Apply: (x*fold(c0/c2)) + fold(c1/c2)
    R-->>V: (x * 2) + 1
    
    V->>V: mutate((x*2)+1, info)
    V-->>V: Simplified result
```

**Rule Applied:**
```cpp
// From Simplify_Div.cpp
rewrite((x * c0 + y) / c1, 
        (x * fold(c0 / c1)) + y / c1, 
        c0 % c1 == 0 && c1 > 0)
```

**Sources:** [src/Simplify_Div.cpp:85-86]()

---

## Bounds-Based Simplification

Many simplifications rely on proving properties through bounds analysis:

```mermaid
graph TD
    Input["min(x, y) where<br/>x ∈ [10,20]<br/>y ∈ [30,40]"] --> BoundsCheck{a_info.bounds >= b_info.bounds?}
    
    BoundsCheck -->|Yes:[10,20] >= [30,40]| ReturnMin["Return x<br/>(minimum is always x)"]
    BoundsCheck -->|No| BoundsCheck2{b_info.bounds >= a_info.bounds?}
    BoundsCheck2 -->|Yes| ReturnMax["Return y"]
    BoundsCheck2 -->|No| TryRules["Try pattern rules"]
    
    TryRules --> AlignmentCheck["Check alignment-based rules"]
    AlignmentCheck --> Result["Simplified or original"]
    
    ReturnMin --> StripLikely["Strip likely() annotations<br/>if present"]
    ReturnMax --> StripLikely
    
    style BoundsCheck fill:#e1ffe1
    style ReturnMin fill:#ffe1e1
```

**Example from Min Simplification:**
```cpp
// Early exit when bounds prove one side dominates
if (a_info.bounds >= b_info.bounds) {
    return strip_likely(b);  // b is always smaller
}
if (b_info.bounds >= a_info.bounds) {
    return strip_likely(a);  // a is always smaller
}
```

**Sources:** [src/Simplify_Min.cpp:39-52](), [src/Simplify_Max.cpp:38-51]()

---

## Alignment-Based Simplification

Alignment information enables additional simplifications:

**Example:** `(x % 8) < 8` where `x` is known to be `8n + 3`:
1. `ExprInfo` for `x % 8` has `alignment = (8, 3)` meaning value is `3`
2. Bounds are calculated as `[3, 3]` (single point)
3. Comparison `3 < 8` simplifies to `true`

**Division Example:** `(x + 5) / 8` where `x` is `8n + 3`:
```cpp
// From Simplify_Div.cpp
// When numerator alignment.remainder is known modulo denominator,
// we can adjust the constant term
rewrite((x + c0) / c1, (x / c1) + fold(c0 / c1), 
        alignment.remainder == (c0 % c1) && c1 > 0)
// (8n+3 + 5) / 8 = (8n+3)/8 + 1 = n + 1
```

**Sources:** [src/Simplify_Div.cpp:122-152]()

---

## Performance Considerations

### Pattern Matching Efficiency

```mermaid
graph LR
    Efficiency["Efficiency Strategies"] --> TypeRange["Node type constraints<br/>min_node_type, max_node_type"]
    Efficiency --> Canonical["Canonical ordering<br/>for commutative ops"]
    Efficiency --> EarlyExit["Early exit rules first<br/>(x+0, x*1, etc.)"]
    Efficiency --> LazyFold["Lazy constant folding<br/>via EVAL_IN_LAMBDA"]
    
    TypeRange -.Example.-> TR["WildConstInt only checks<br/>IntImm nodes"]
    Canonical -.Example.-> CO["x+c always has constant<br/>on right after commute"]
    EarlyExit -.Example.-> EE["Check x+0 before<br/>complex patterns"]
    LazyFold -.Example.-> LF["fold() only evaluates<br/>if pattern matches"]
```

### Compilation Time Impact

The template-heavy `IRMatcher` system is designed for:
- **Compile-time optimization:** Pattern matching logic is force-inlined via `HALIDE_ALWAYS_INLINE`
- **Zero runtime overhead:** All pattern type checking happens at compile time
- **Minimal state:** `MatcherState` is stack-allocated with fixed size (6 wildcards max)

**Sources:** [src/IRMatch.h:82-136](), [src/IRMatch.h:92]()

---

## Testing and Validation

The simplifier includes comprehensive testing:

```cpp
// From test/correctness/simplify.cpp
check(x + 0, x);
check((x + 3) + 4, x + 7);
check((x * 8) / 4, x * 2);
check(min(max(x, y), x), x);
```

**Random Probing for Failed Proofs:**
When `can_prove()` fails to prove something, it attempts to find a counter-example by randomly substituting values, helping identify simplifier weaknesses.

**Sources:** [test/correctness/simplify.cpp:25-50](), [src/Simplify.cpp:420-480]()

---

# Page: Vectorization and Deinterleaving

# Vectorization and Deinterleaving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Deinterleave.cpp](src/Deinterleave.cpp)
- [src/HexagonOffload.h](src/HexagonOffload.h)
- [src/Lower.h](src/Lower.h)
- [src/VectorizeLoops.cpp](src/VectorizeLoops.cpp)
- [test/correctness/host_alignment.cpp](test/correctness/host_alignment.cpp)
- [test/correctness/interleave.cpp](test/correctness/interleave.cpp)
- [test/correctness/predicated_store_load.cpp](test/correctness/predicated_store_load.cpp)
- [test/correctness/vectorize_nested.cpp](test/correctness/vectorize_nested.cpp)

</details>



## Purpose and Scope

This page documents the **VectorizeLoops** pass and **Deinterleaving** transformations in Halide's IR optimization pipeline. These systems convert scalar loops marked with `ForType::Vectorized` into SIMD vector operations and optimize patterns involving interleaved memory access. This pass occurs during the lowering pipeline after loop nest construction (see [4.3](#4.3)) and before code generation (see [6](#6)).

For information about the Simplify pass that often follows vectorization, see [5.2](#5.2).

---

## System Overview

```mermaid
graph TB
    Input["Input: Stmt with<br/>ForType::Vectorized loops"]
    
    VectorizeLoops["vectorize_loops(Stmt)"]
    
    VectorSubs["VectorSubs<br/>Replace scalar vars<br/>with vector exprs"]
    
    PredicateCheck{"Divergent<br/>control flow?"}
    
    PredicateLoadStore["PredicateLoadStore<br/>Add predicated<br/>loads/stores"]
    
    Scalarize["scalarize()<br/>Fall back to<br/>serial execution"]
    
    ScalarizeCheck{"Can<br/>vectorize?"}
    
    Interleaver["Interleaver<br/>Rewrite interleaved<br/>store patterns"]
    
    Deinterleaver["Deinterleaver<br/>Extract specific lanes<br/>from vectors"]
    
    RewriteAlloc["RewriteAccessToVectorAlloc<br/>Adjust indices for<br/>vectorized allocations"]
    
    Output["Output: Vectorized IR<br/>with vector ops"]
    
    Input --> VectorizeLoops
    VectorizeLoops --> VectorSubs
    VectorSubs --> PredicateCheck
    
    PredicateCheck -->|Yes| PredicateLoadStore
    PredicateCheck -->|No| ScalarizeCheck
    
    PredicateLoadStore --> ScalarizeCheck
    
    ScalarizeCheck -->|No| Scalarize
    ScalarizeCheck -->|Yes| RewriteAlloc
    
    Scalarize --> Output
    RewriteAlloc --> Interleaver
    Interleaver --> Deinterleaver
    Deinterleaver --> Output
    
    style VectorSubs fill:#f9f9f9
    style PredicateLoadStore fill:#f9f9f9
    style Interleaver fill:#f9f9f9
    style Deinterleaver fill:#f9f9f9
```

**Sources:** [src/VectorizeLoops.cpp:472-1946](), [src/Deinterleave.cpp:1-849]()

---

## Core Components

### Entry Point and Main Classes

| Component | Location | Purpose |
|-----------|----------|---------|
| `vectorize_loops()` | [src/VectorizeLoops.cpp:1946]() | Main entry point for vectorization pass |
| `VectorSubs` | [src/VectorizeLoops.cpp:482-1179]() | Substitutes vector expressions for scalar variables |
| `PredicateLoadStore` | [src/VectorizeLoops.cpp:365-470]() | Wraps predicated loads/stores for divergent control flow |
| `Deinterleaver` | [src/Deinterleave.cpp:179-406]() | Extracts specific lanes from vector expressions |
| `Interleaver` | [src/Deinterleave.cpp:452-802]() | Recognizes and optimizes interleaved memory patterns |
| `RewriteAccessToVectorAlloc` | [src/VectorizeLoops.cpp:311-349]() | Adjusts memory access for vectorized allocations |
| `SerializeLoops` | [src/VectorizeLoops.cpp:351-362]() | Converts failed vectorization attempts to serial loops |

**Sources:** [src/VectorizeLoops.cpp:1-50](), [src/Deinterleave.cpp:1-50]()

---

## Vectorization Process

### Scalar to Vector Transformation Flow

```mermaid
graph LR
    ScalarLoop["For loop:<br/>for(x, 0, N)<br/>ForType::Vectorized"]
    
    VarReplacement["Variable x replaced<br/>with vector expression"]
    
    RampCase["Dense access:<br/>ramp(min, 1, lanes)"]
    
    BroadcastCase["Uniform access:<br/>broadcast(min, lanes)"]
    
    WidenOps["Widen all operations<br/>to vector width"]
    
    LoadStore["Vectorize loads/stores:<br/>Load/Store with<br/>vector indices"]
    
    VectorIR["Vector IR:<br/>operations on<br/>vector types"]
    
    ScalarLoop --> VarReplacement
    VarReplacement --> RampCase
    VarReplacement --> BroadcastCase
    
    RampCase --> WidenOps
    BroadcastCase --> WidenOps
    
    WidenOps --> LoadStore
    LoadStore --> VectorIR
```

**Sources:** [src/VectorizeLoops.cpp:482-552](), [src/VectorizeLoops.cpp:630-642]()

### VectorSubs Class Architecture

The `VectorSubs` class maintains context during vectorization:

| Member | Type | Purpose |
|--------|------|---------|
| `vectorized_vars` | `std::vector<VectorizedVar>` | Stack of vectorized loop vars (name, min, lanes) |
| `replacements` | `std::map<string, Expr>` | Maps var names to vector expressions (ramp/broadcast) |
| `scope` | `Scope<Expr>` | Original scalar let expressions |
| `vector_scope` | `Scope<Expr>` | Vectorized let expressions |
| `containing_lets` | `vector<pair<string, Expr>>` | Let chain for scalarization fallback |

**Key methods:**

- **`visit(const Variable*)`** [src/VectorizeLoops.cpp:543-552](): Replaces scalar variables with vector equivalents
- **`visit(const Load*)`** [src/VectorizeLoops.cpp:630-642](): Widens loads to vector width
- **`visit(const Store*)`** [src/VectorizeLoops.cpp:824-838](): Widens stores to vector width
- **`visit(const Call*)`** [src/VectorizeLoops.cpp:644-747](): Handles special call types (trace, if_then_else, prefetch)
- **`visit(const Let*)`** [src/VectorizeLoops.cpp:749-781](): Tracks vectorized let expressions
- **`mutate_binary_operator()`** [src/VectorizeLoops.cpp:554-563](): Widens arithmetic operations

**Sources:** [src/VectorizeLoops.cpp:482-516](), [src/VectorizeLoops.cpp:543-747]()

---

## Predicated Execution

### Control Flow Divergence Handling

When vectorizing loops with conditionals, different SIMD lanes may need different execution paths. Instead of scalarizing, Halide uses **predication**:

```mermaid
graph TD
    VectorCond["Vector condition:<br/>lanes > 1"]
    
    CheckLikely{"Contains<br/>likely() intrinsic?"}
    
    AllTrue["Extract all_true:<br/>bounds_of_lanes(cond).min"]
    
    TryPredicate["Try PredicateLoadStore"]
    
    CheckValid{"Valid<br/>predication?"}
    
    PredicatedCode["Predicated loads/stores:<br/>Load/Store with<br/>vector predicate"]
    
    ScalarFallback["Scalarize:<br/>Convert to serial loop"]
    
    VectorCond --> CheckLikely
    
    CheckLikely -->|Yes| AllTrue
    CheckLikely -->|No| TryPredicate
    
    AllTrue --> TryPredicate
    TryPredicate --> CheckValid
    
    CheckValid -->|Yes| PredicatedCode
    CheckValid -->|No| ScalarFallback
```

**Sources:** [src/VectorizeLoops.cpp:844-923]()

### PredicateLoadStore Class

The `PredicateLoadStore` mutator wraps loads and stores with vector predicates:

**Inputs:**
- `var`: Name of vectorized loop variable
- `vector_predicate`: Vector-width boolean expression
- `lanes`: Number of vector lanes

**Operation:**
- Traverses the statement body
- Wraps each Load/Store with the predicate using `merge_predicate()`
- Validates that predication is safe (no atomics, side effects)

**Example transformation:**
```
// Before
if (x < limit) {
  dst[x] = src[x]
}

// After (conceptual)
dst[ramp(0,1,N)] = load(src, ramp(0,1,N), predicate=(ramp(0,1,N) < broadcast(limit, N)))
```

**Sources:** [src/VectorizeLoops.cpp:365-470]()

### Tail Strategies

The `TailStrategy` enum controls handling of partial vectors at loop boundaries:

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `RoundUp` | Round extent up to vector width | Known aligned allocations |
| `GuardWithIf` | Scalar if-then-else for tail | Safe default |
| `Predicate` | Predicate all loads/stores | AVX-512, SVE architectures |
| `PredicateLoads` | Only predicate loads | Architectures with predicated load but not store |
| `PredicateStores` | Only predicate stores | Architectures with predicated store but not load |

**Sources:** [src/VectorizeLoops.cpp:72-112](), [test/correctness/predicated_store_load.cpp:71-112]()

---

## Deinterleaving System

### Deinterleaver Class

The `Deinterleaver` extracts specific lanes from vector expressions based on:

```mermaid
graph LR
    Input["Vector Expr:<br/>lanes = N"]
    
    Params["Parameters:<br/>starting_lane<br/>lane_stride<br/>new_lanes"]
    
    Extract["Extract lanes:<br/>indices = starting_lane,<br/>starting_lane + lane_stride,<br/>..."]
    
    Transform["Transform IR nodes:<br/>Ramp, Broadcast,<br/>Load, Shuffle, etc."]
    
    Output["Result Expr:<br/>lanes = new_lanes"]
    
    Input --> Params
    Params --> Extract
    Extract --> Transform
    Transform --> Output
```

**Key transformations:**

| Node Type | Transformation |
|-----------|---------------|
| `Ramp` | `ramp(base + starting_lane*stride, stride*lane_stride, new_lanes)` |
| `Broadcast` | Returns scalar if `new_lanes==1`, else broadcasts with new lane count |
| `Load` | Preserves alignment only if `starting_lane==0` |
| `Variable` | Looks up specialized even/odd/mod3 variants from `external_lets` |
| `Shuffle` | Extracts subset of shuffle indices |

**Sources:** [src/Deinterleave.cpp:179-406](), [src/Deinterleave.cpp:408-448]()

### Helper Functions

```
extract_even_lanes(Expr e) -> Expr
  // Returns deinterleave(e, 0, 2, e.lanes()/2)
  
extract_odd_lanes(Expr e) -> Expr
  // Returns deinterleave(e, 1, 2, e.lanes()/2)
  
extract_lane(Expr e, int lane) -> Expr
  // Returns deinterleave(e, lane, e.lanes(), 1)
  
extract_mod3_lanes(Expr e, int lane) -> Expr
  // Returns deinterleave(e, lane, 3, e.lanes()/3)
```

**Sources:** [src/Deinterleave.cpp:416-448]()

---

## Interleaving Optimization

### Interleaver Class

The `Interleaver` recognizes patterns that benefit from deinterleaving and optimizes interleaved store sequences:

```mermaid
graph TB
    TraverseLet["Traverse Let/LetStmt"]
    
    CheckVector{"Is value<br/>vectorized?"}
    
    CreateVariants["Create specialized lets:<br/>.even_lanes<br/>.odd_lanes<br/>.lanes_0/1/2_of_3"]
    
    GatherStores["gather_stores():<br/>Detect strided<br/>store patterns"]
    
    CheckStride{"Multiple stores<br/>with same stride?"}
    
    CombineStores["Combine into single<br/>interleaved store"]
    
    DeinterleaveExpr["deinterleave_expr():<br/>Split expressions<br/>per lane"]
    
    TraverseLet --> CheckVector
    CheckVector -->|Yes| CreateVariants
    CheckVector -->|No| GatherStores
    
    CreateVariants --> GatherStores
    GatherStores --> CheckStride
    
    CheckStride -->|Yes| CombineStores
    CheckStride -->|No| DeinterleaveExpr
    
    CombineStores --> DeinterleaveExpr
```

**Sources:** [src/Deinterleave.cpp:452-802]()

### Store Gathering Algorithm

The `gather_stores()` method combines strided stores:

**Algorithm:**
1. Find first store with ramp index of stride > 1
2. Use `StoreCollector` to find matching strided stores
3. Verify all offsets [0, stride) are covered
4. Check total lanes don't overflow type system
5. Construct single interleaved store

**Example:**
```
// Before
store(buf, ramp(base, 3, 4), value_a)      // offsets 0,3,6,9
store(buf, ramp(base+1, 3, 4), value_b)    // offsets 1,4,7,10
store(buf, ramp(base+2, 3, 4), value_c)    // offsets 2,5,8,11

// After
store(buf, ramp(base, 1, 12), 
      interleave(value_a, value_b, value_c))  // offsets 0-11
```

**Sources:** [src/Deinterleave.cpp:645-781]()

### StoreCollector Class

Helper class to collect strided stores within a code block:

**Constraints:**
- Stops at inner constructs (For, IfThenElse, ProducerConsumer, Allocate)
- Avoids reordering loads from same buffer
- Stops at impure calls
- Collects up to `max_stores` matching stores

**Sources:** [src/Deinterleave.cpp:22-170](), [src/Deinterleave.cpp:172-177]()

---

## Specialized Let Variables

For vector let expressions, the `Interleaver` creates specialized versions:

```mermaid
graph LR
    VectorLet["let x = vector_expr"]
    
    EvenLanes["let x.even_lanes =<br/>extract_even_lanes(x)"]
    
    OddLanes["let x.odd_lanes =<br/>extract_odd_lanes(x)"]
    
    Mod3_0["let x.lanes_0_of_3 =<br/>extract_mod3_lanes(x, 0)"]
    
    Mod3_1["let x.lanes_1_of_3 =<br/>extract_mod3_lanes(x, 1)"]
    
    Mod3_2["let x.lanes_2_of_3 =<br/>extract_mod3_lanes(x, 2)"]
    
    VectorLet --> EvenLanes
    VectorLet --> OddLanes
    VectorLet --> Mod3_0
    VectorLet --> Mod3_1
    VectorLet --> Mod3_2
```

**Purpose:** These specialized lets are created when:
- Vector lanes are divisible by 2 (even/odd)
- Vector lanes are divisible by 3 (mod3)

They allow the `Deinterleaver` to reference pre-computed lane subsets rather than repeatedly extracting lanes.

**Sources:** [src/Deinterleave.cpp:469-512](), [src/Deinterleave.cpp:296-326]()

---

## Nested Vectorization

Halide supports vectorizing multiple loop levels. The `VectorSubs` maintains a stack of `VectorizedVar`:

```mermaid
graph TB
    OuterLoop["Outer vectorized loop:<br/>for(y, 0, H) vectorized"]
    
    InnerLoop["Inner vectorized loop:<br/>for(x, 0, W) vectorized"]
    
    StackPush["Push y to vectorized_vars:<br/>{name='y', min=0, lanes=H_vec}"]
    
    InnerVectorize["Vectorize inner:<br/>Push x to stack"]
    
    ComposedExpr["Composed expression:<br/>x = ramp(0, 1, W_vec)<br/>y = broadcast(ramp(0,1,H_vec), W_vec)"]
    
    Body["Process loop body<br/>with composed vectors"]
    
    StackPop["Pop vectorized_vars"]
    
    OuterLoop --> StackPush
    StackPush --> InnerLoop
    InnerLoop --> InnerVectorize
    InnerVectorize --> ComposedExpr
    ComposedExpr --> Body
    Body --> StackPop
```

**Example:**
```
// Nested vectorized loops
for (vectorized y, 0, 8):
  for (vectorized x, 0, 16):
    f(x, y) = g(x) + h(y)

// x becomes: ramp(0, 1, 16)
// y becomes: broadcast(ramp(0, 1, 8), 16)  // 16 copies of each y value
```

**Sources:** [src/VectorizeLoops.cpp:474-479](), [src/VectorizeLoops.cpp:1182-1278](), [test/correctness/vectorize_nested.cpp:1-328]()

---

## Interleaved Ramps

### Pattern Recognition

The `is_interleaved_ramp()` function recognizes ramps with repeated structure:

| Pattern | Example | Structure |
|---------|---------|-----------|
| Regular ramp | `<0 1 2 3 4 5 6 7>` | `lanes=8, inner_rep=1, outer_rep=1` |
| Inner repetition | `<0 0 2 2 4 4 6 6>` | `lanes=8, inner_rep=2, outer_rep=1` |
| Outer repetition | `<0 2 4 6 0 2 4 6>` | `lanes=8, inner_rep=1, outer_rep=2` |
| Broadcast | `<5 5 5 5 5 5 5 5>` | `lanes=8, inner_rep=0, outer_rep=0` |

**Recognized patterns:**
- `Ramp(broadcast(base, N), broadcast(stride, N), lanes)` → inner repetitions
- `Broadcast(ramp(base, stride, N), M)` → outer repetitions
- Arithmetic on interleaved ramps (add, sub, mul, div, mod)

**Sources:** [src/VectorizeLoops.cpp:197-305]()

### InterleavedRamp Structure

```
struct InterleavedRamp {
    Expr base;              // Starting value
    Expr stride;            // Step between elements
    int lanes;              // Total number of lanes
    int inner_repetitions;  // Repetitions within each group
    int outer_repetitions;  // Repetitions of entire pattern
};
```

**Sources:** [src/VectorizeLoops.cpp:197-200]()

---

## Bounds of Lanes

The `bounds_of_lanes()` function computes exact min/max values across vector lanes:

```mermaid
graph TD
    Input["Vector Expr"]
    
    CheckType{"Node type?"}
    
    Arithmetic["Add/Sub/Mul/Div:<br/>Compute bounds<br/>from operands"]
    
    Comparison["LT/LE:<br/>Compute min/max<br/>truth values"]
    
    Ramp["Ramp:<br/>base to<br/>base+(lanes-1)*stride"]
    
    Broadcast["Broadcast:<br/>Same value<br/>for min and max"]
    
    VectorReduce["Fallback:<br/>VectorReduce::Min/Max"]
    
    Output["Interval:<br/>{min, max}"]
    
    Input --> CheckType
    CheckType --> Arithmetic
    CheckType --> Comparison
    CheckType --> Ramp
    CheckType --> Broadcast
    CheckType --> VectorReduce
    
    Arithmetic --> Output
    Comparison --> Output
    Ramp --> Output
    Broadcast --> Output
    VectorReduce --> Output
```

**Purpose:** Used to determine properties of vectorized conditions, particularly for `likely()` intrinsics where we need to know if *all* lanes are true.

**Sources:** [src/VectorizeLoops.cpp:46-192]()

---

## Scalarization

### When Vectorization Fails

```mermaid
graph TD
    AttemptVectorize["Attempt vectorization"]
    
    CheckIssues{"Issues found?"}
    
    ComplexControl["Complex control flow:<br/>Non-vectorizable<br/>if conditions"]
    
    Atomics["Atomic operations:<br/>Predicated atomics<br/>not supported"]
    
    ImpureCalls["Impure calls:<br/>Side effects can't<br/>be vectorized"]
    
    ScalarizeFunc["scalarize(stmt):<br/>Convert to serial loop"]
    
    ExtractLanes["For each lane:<br/>Extract scalar value<br/>from vector expr"]
    
    SerialLoop["Emit serial loop<br/>with scalar body"]
    
    AttemptVectorize --> CheckIssues
    CheckIssues -->|Yes| ComplexControl
    CheckIssues -->|Yes| Atomics
    CheckIssues -->|Yes| ImpureCalls
    
    ComplexControl --> ScalarizeFunc
    Atomics --> ScalarizeFunc
    ImpureCalls --> ScalarizeFunc
    
    ScalarizeFunc --> ExtractLanes
    ExtractLanes --> SerialLoop
```

**The `scalarize()` function:**
1. Wraps vectorized loops with `SerializeLoops` to convert to `ForType::Serial`
2. Extracts individual lanes using `Shuffle::make_slice()`
3. Rebuilds scalar computation for each lane
4. Can optionally preserve context (containing lets)

**Sources:** [src/VectorizeLoops.cpp:1280-1357](), [src/VectorizeLoops.cpp:351-362]()

---

## Special Cases and Edge Cases

### Call Vectorization

| Call Type | Handling |
|-----------|----------|
| `trace` | Aggregate lanes into single trace event with struct-of-vectors |
| `trace` (begin/end_realization) | Compute min/max across lanes for proper extent |
| `if_then_else` (2 args) | Convert to predicated load |
| `prefetch` | Keep scalar (extract lane 0 from vectorized args) |
| Pure calls | Widen all arguments to max lane width |
| Impure calls | Causes vectorization failure |

**Sources:** [src/VectorizeLoops.cpp:644-747]()

### Allocations Inside Vectorized Loops

When an allocation appears inside a vectorized loop, it needs a separate copy per lane:

**Transformation:**
```
// Before
for (vectorized v, 0, N):
  allocate temp[10]
  temp[i] = ...

// After (conceptual)
allocate temp[10 * lanes]
temp[i * lanes + v] = ...
```

The `RewriteAccessToVectorAlloc` class adjusts indices: `index → index * lanes + var`

**Sources:** [src/VectorizeLoops.cpp:311-349]()

### Atomic Operations

Predicated atomic stores are **not supported**. If a vectorized loop contains an atomic operation, the system must scalarize or fail compilation.

**Sources:** [src/VectorizeLoops.cpp:383-388](), [test/correctness/predicated_store_load.cpp:467-483]()

### Vector Reductions

`VectorReduce` nodes (horizontal operations like sum across lanes) cannot be predicated:

```
valid = valid && is_const_one(vector_predicate);
```

**Sources:** [src/VectorizeLoops.cpp:455-459]()

---

## Integration with Other Passes

### Before Vectorization

1. **ScheduleFunctions** ([4.3](#4.3)) - Creates loop nests with `ForType::Vectorized`
2. **BoundsInference** ([4.2](#4.2)) - Determines memory access regions
3. **StorageFlattening** ([4.4](#4.4)) - Converts multi-dimensional to linear indices

**Sources:** [src/Lower.h:1-59]()

### After Vectorization

1. **Simplify** ([5.2](#5.2)) - Folds vector operations, simplifies ramps
2. **Deinterleave** - Optimizes interleaved patterns (called from `vectorize_loops`)
3. **Architecture-specific passes**:
   - `CodeGen_X86` - Matches SSE/AVX/AVX512 intrinsics ([6.2](#6.2))
   - `CodeGen_ARM` - Matches NEON/SVE intrinsics ([6.2](#6.2))
   - `CodeGen_Hexagon` - Optimizes for HVX ([6.2](#6.2))

**Sources:** [src/VectorizeLoops.cpp:1946-2076]()

---

## Testing and Validation

### Key Test Cases

| Test File | Coverage |
|-----------|----------|
| `test/correctness/predicated_store_load.cpp` | Predicated loads/stores, tail strategies |
| `test/correctness/interleave.cpp` | Store gathering, interleave patterns |
| `test/correctness/vectorize_nested.cpp` | Nested vectorization, compute_at |
| `test/correctness/host_alignment.cpp` | Alignment preservation through vectorization |

**Example test pattern:**
```cpp
// From predicated_store_load.cpp
f.vectorize(x, 32, TailStrategy::Predicate);
f.add_custom_lowering_pass(
    new CheckPredicatedStoreLoad(expected_stores, expected_loads));
```

**Sources:** [test/correctness/predicated_store_load.cpp:1-558](), [test/correctness/interleave.cpp:1-410](), [test/correctness/vectorize_nested.cpp:1-328]()

---

## Implementation Details

### Widen Operations

The `widen(Expr e, int lanes)` helper adjusts vector width:

```cpp
if (e.type().lanes() == lanes) {
    return e;
} else if (lanes % e.type().lanes() == 0) {
    return Broadcast::make(e, lanes / e.type().lanes());
}
```

**Purpose:** Ensures operands of binary operations have matching lane counts.

**Sources:** [src/VectorizeLoops.cpp:505-515]()

### Widened Variable Names

For vectorized lets, the system creates widened variable names:

```cpp
string get_widened_var_name(const string &name) {
    return name + ".widened." + vectorized_vars.back().name;
}
```

This allows tracking both scalar and vector versions of let-bound variables.

**Sources:** [src/VectorizeLoops.cpp:539-541]()

---

## Performance Considerations

### When Vectorization is Beneficial

- **Dense memory access**: Contiguous loads/stores with stride 1
- **Uniform computation**: Same operation across all lanes
- **Limited branching**: Minimal control flow divergence
- **Good alignment**: Memory addresses aligned to vector width

### When to Avoid Vectorization

- **Sparse access**: Irregular memory patterns (use gather/scatter if available)
- **Heavy branching**: Complex per-lane conditionals
- **Narrow loops**: Iteration count less than 2x vector width
- **Data dependencies**: Loop-carried dependencies between iterations

### Architecture-Specific Notes

| Architecture | Vector Width | Predication Support | Notes |
|--------------|--------------|---------------------|-------|
| x86 SSE | 128-bit | Limited | Use GuardWithIf for tails |
| x86 AVX/AVX2 | 256-bit | Limited | Similar to SSE |
| x86 AVX-512 | 512-bit | Full (k-registers) | TailStrategy::Predicate optimal |
| ARM NEON | 128-bit | Limited | Use GuardWithIf |
| ARM SVE | Scalable | Full | TailStrategy::Predicate optimal |
| Hexagon HVX | 512/1024-bit | Full | Predication well-supported |

**Sources:** Based on target-specific code generation in [src/CodeGen_X86.cpp](), [src/CodeGen_ARM.cpp](), [src/CodeGen_Hexagon.cpp]()

---

# Page: Type System and C++ Mangling

# Type System and C++ Mangling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Buffer.h](src/Buffer.h)
- [src/CPlusPlusMangle.cpp](src/CPlusPlusMangle.cpp)
- [src/CPlusPlusMangle.h](src/CPlusPlusMangle.h)
- [src/Type.cpp](src/Type.cpp)
- [src/Type.h](src/Type.h)
- [src/runtime/HalideBuffer.h](src/runtime/HalideBuffer.h)
- [test/correctness/halide_buffer.cpp](test/correctness/halide_buffer.cpp)

</details>



This document describes Halide's type system and C++ name mangling infrastructure. The type system provides runtime type representation for scalar and vector types, including handle types that represent C++ pointers and references. C++ name mangling enables type-safe linkage with external C++ functions by generating platform-specific mangled names according to ABI specifications.

For information about IR type checking and simplification, see section 5.2. For code generation and LLVM type mapping, see section 6.1.

---

## Type Representation

### Core Type Structure

Halide's type system is built on two primary structures: the runtime `halide_type_t` and the compiler's `Type` class.

**Runtime Type Structure**

```mermaid
graph TB
    halide_type_t["halide_type_t<br/>(runtime/HalideRuntime.h)"]
    code["code: uint8_t<br/>Int/UInt/Float/BFloat/Handle"]
    bits["bits: uint8_t<br/>1-255 bits per element"]
    lanes["lanes: uint16_t<br/>1-65535 vector lanes"]
    
    halide_type_t --> code
    halide_type_t --> bits
    halide_type_t --> lanes
    
    Type["Type<br/>(src/Type.h)"]
    type_field["halide_type_t type"]
    handle_type_ptr["halide_handle_cplusplus_type* handle_type"]
    
    Type --> type_field
    Type --> handle_type_ptr
    
    type_field -.wraps.-> halide_type_t
```

Sources: [src/Type.h:281-536](), [src/runtime/HalideRuntime.h:72-111]()

The `Type` class provides a higher-level interface with additional methods for type manipulation and handle type information:

| Type Code | Construction Function | Example Types |
|-----------|----------------------|---------------|
| `halide_type_int` | `Int(bits, lanes)` | `Int(32)`, `Int(8, 16)` |
| `halide_type_uint` | `UInt(bits, lanes)` | `UInt(16)`, `Bool()` (UInt(1)) |
| `halide_type_float` | `Float(bits, lanes)` | `Float(32)`, `Float(64)` |
| `halide_type_bfloat` | `BFloat(bits, lanes)` | `BFloat(16)` |
| `halide_type_handle` | `Handle(lanes, info)` | `Handle()`, `type_of<T*>()` |

Sources: [src/Type.h:538-572](), [src/Type.cpp:1-352]()

### Type Construction and Queries

```mermaid
graph LR
    subgraph "Type Construction"
        template["type_of&lt;T&gt;()"]
        factory["Int/UInt/Float/BFloat/Bool/Handle()"]
    end
    
    subgraph "Type Class"
        Type["Type"]
        methods["code()<br/>bits()<br/>lanes()<br/>is_int()<br/>is_uint()<br/>is_float()<br/>is_handle()<br/>is_vector()"]
    end
    
    subgraph "Type Modification"
        with_code["with_code(new_code)"]
        with_bits["with_bits(new_bits)"]
        with_lanes["with_lanes(new_lanes)"]
        element_of["element_of()"]
        widen["widen()/narrow()"]
    end
    
    template --> Type
    factory --> Type
    Type --> methods
    Type --> with_code
    Type --> with_bits
    Type --> with_lanes
    Type --> element_of
    Type --> widen
```

Sources: [src/Type.h:297-536](), [src/Type.cpp:28-102]()

**Key Type Methods:**

- `code()` - Returns type code (Int/UInt/Float/BFloat/Handle)
- `bits()` - Bit width per element (1-255)
- `lanes()` - Vector lanes (1 for scalar, >1 for vector)
- `bytes()` - Bytes per scalar element: `(bits() + 7) / 8`
- `is_vector()` / `is_scalar()` - Check dimensionality
- `can_represent(Type)` / `can_represent(int64_t/uint64_t/double)` - Test if type can represent values
- `max()` / `min()` - Return expressions for type bounds

Sources: [src/Type.h:296-536](), [src/Type.cpp:28-223]()

---

## Handle Types and C++ Type Information

Handle types represent pointers, references, and composite C++ types. The handle type system captures full C++ type information for type-safe external function calls.

### Handle Type Structure

```mermaid
graph TB
    subgraph "Type Information"
        Type["Type<br/>code=Handle, bits=64"]
        handle_type["handle_type: halide_handle_cplusplus_type*"]
    end
    
    subgraph "halide_handle_cplusplus_type"
        inner_name["inner_name: halide_cplusplus_type_name<br/>{CPPTypeType, name}"]
        namespaces["namespaces: vector&lt;string&gt;<br/>{'std', 'chrono'}"]
        enclosing_types["enclosing_types: vector&lt;halide_cplusplus_type_name&gt;<br/>{OuterClass, InnerClass}"]
        cpp_type_modifiers["cpp_type_modifiers: vector&lt;uint8_t&gt;<br/>{Const|Pointer, Pointer}"]
        reference_type["reference_type: ReferenceType<br/>NotReference/LValueReference/RValueReference"]
    end
    
    subgraph "CPPTypeType Enum"
        Simple["Simple: int, float, bool"]
        Struct["Struct: struct Foo"]
        Class["Class: class Foo"]
        Union["Union: union Foo"]
        Enum["Enum: enum Foo"]
    end
    
    Type --> handle_type
    handle_type --> inner_name
    handle_type --> namespaces
    handle_type --> enclosing_types
    handle_type --> cpp_type_modifiers
    handle_type --> reference_type
    
    inner_name -.type.-> Simple
    inner_name -.type.-> Struct
    inner_name -.type.-> Class
    inner_name -.type.-> Union
    inner_name -.type.-> Enum
```

Sources: [src/Type.h:28-124](), [src/Type.h:396-397]()

### Type Modifiers

Type modifiers are stored as a vector of `uint8_t` bitmasks, ordered from innermost to outermost:

| Modifier Flag | Bit | Meaning | Example |
|--------------|-----|---------|---------|
| `Const` | 0x01 | const qualifier | `const int*` |
| `Volatile` | 0x02 | volatile qualifier | `volatile int*` |
| `Restrict` | 0x04 | restrict qualifier | `int* restrict` |
| `Pointer` | 0x08 | pointer indirection | `int*` |
| `FunctionTypedef` | 0x10 | function pointer | `void (*fn)()` |

**Example:** `const int * volatile * restrict` would have modifiers:
1. `Const` (innermost: const int)
2. `Pointer | Volatile` (pointer to const int, volatile)
3. `Pointer | Restrict` (outermost: restrict pointer)

Sources: [src/Type.h:84-95]()

### Type Traits and Registration

```mermaid
graph TB
    subgraph "C++ Type to Halide Type"
        template["template&lt;typename T&gt;<br/>type_of&lt;T&gt;()"]
        halide_type_of["halide_type_of&lt;T&gt;()<br/>(from HalideRuntime.h)"]
        handle_traits["halide_handle_traits&lt;T&gt;::type_info()"]
    end
    
    subgraph "Type Registration"
        c_type_to_name["halide_c_type_to_name&lt;T&gt;"]
        known_types["HALIDE_DECLARE_EXTERN_SIMPLE_TYPE<br/>HALIDE_DECLARE_EXTERN_STRUCT_TYPE<br/>HALIDE_DECLARE_EXTERN_CLASS_TYPE"]
    end
    
    subgraph "Runtime Type Construction"
        make_method["halide_handle_cplusplus_type::make&lt;T&gt;()"]
        extract_info["Extract modifiers, namespaces,<br/>enclosing types from T"]
    end
    
    template --> halide_type_of
    template --> handle_traits
    handle_traits --> c_type_to_name
    c_type_to_name --> known_types
    handle_traits --> make_method
    make_method --> extract_info
```

Sources: [src/Type.h:132-239](), [src/Type.h:569-572]()

**Declaring Custom Handle Types:**

```cpp
// User code
struct MyCustomStruct { ... };
HALIDE_DECLARE_EXTERN_STRUCT_TYPE(MyCustomStruct);

// Now usable in Generators and external functions
class MyGenerator : public Generator<MyGenerator> {
    Input<Buffer<>> input{"input"};
    Param<const MyCustomStruct*> config{"config"};
    ...
};
```

Sources: [src/Type.h:141-197]()

---

## C++ Name Mangling

Halide generates mangled C++ function names for external function declarations, enabling type-safe linkage with C++ libraries. The mangling scheme depends on the target platform.

### Mangling Architecture

```mermaid
graph TB
    subgraph "Input"
        func_name["Function name"]
        namespaces["Namespaces: vector&lt;string&gt;"]
        return_type["Return Type"]
        args["Arguments: vector&lt;ExternFuncArgument&gt;"]
        target["Target (OS, arch, bits)"]
    end
    
    subgraph "Platform Selection"
        dispatcher["cplusplus_function_mangled_name()"]
        windows_check{{"target.os == Windows?"}}
    end
    
    subgraph "Windows Mangling"
        win_mangle["WindowsMangling::<br/>cplusplus_function_mangled_name()"]
        win_qual["Qualifier encoding:<br/>P/Q/R/S for pointer+CV"]
        win_types["Type codes:<br/>H=int32, I=uint32, M=float"]
        win_subs["Substitution (0-9):<br/>First 10 repeated types"]
        win_result["?name@ns@@YAHH@Z"]
    end
    
    subgraph "Itanium ABI Mangling"
        itanium_mangle["ItaniumABIMangling::<br/>cplusplus_function_mangled_name()"]
        itanium_qual["Qualifier encoding:<br/>K=const, V=volatile, P=pointer"]
        itanium_types["Type codes:<br/>i=int32, j=uint32, f=float"]
        itanium_subs["Substitution:<br/>S_, S0_, S1_... SAA_"]
        itanium_result["_ZN2ns4nameEi"]
    end
    
    func_name --> dispatcher
    namespaces --> dispatcher
    return_type --> dispatcher
    args --> dispatcher
    target --> dispatcher
    
    dispatcher --> windows_check
    windows_check -->|Yes| win_mangle
    windows_check -->|No| itanium_mangle
    
    win_mangle --> win_qual
    win_mangle --> win_types
    win_mangle --> win_subs
    win_qual --> win_result
    win_types --> win_result
    win_subs --> win_result
    
    itanium_mangle --> itanium_qual
    itanium_mangle --> itanium_types
    itanium_mangle --> itanium_subs
    itanium_qual --> itanium_result
    itanium_types --> itanium_result
    itanium_subs --> itanium_result
```

Sources: [src/CPlusPlusMangle.cpp:618-626](), [src/CPlusPlusMangle.h:20-28]()

### Itanium ABI Mangling

The Itanium C++ ABI is used on Linux, macOS, iOS, and most Unix-like systems.

**Basic Structure:**
- `_Z` - Prefix for all mangled names
- `N...E` - Nested name (with namespaces/enclosing types)
- Length-prefixed identifiers: `3foo` = "foo"
- Type encodings: single character per basic type
- Substitutions: `S_`, `S0_`, `S1_`, etc.

**Type Encoding Table:**

| Halide Type | Itanium Code | Notes |
|-------------|--------------|-------|
| `Int(8)` | `a` | signed char |
| `UInt(1)` | `b` | bool |
| `UInt(8)` | `h` | unsigned char |
| `Int(16)` | `s` | short |
| `UInt(16)` | `t` | unsigned short |
| `Int(32)` | `i` or `l` | int (Hexagon uses `l`) |
| `UInt(32)` | `j` or `m` | unsigned (Hexagon uses `m`) |
| `Int(64)` | `l` or `x` | long (macOS/iOS/32-bit use `x`) |
| `UInt(64)` | `m` or `y` | unsigned long (macOS/iOS/32-bit use `y`) |
| `Float(32)` | `f` | float |
| `Float(64)` | `d` | double |

Sources: [src/CPlusPlusMangle.cpp:328-371](), [src/CPlusPlusMangle.cpp:528-593]()

**Substitution Mechanism:**

The Itanium ABI uses substitutions to compress repeated type references:
- Track all prefixes of nested names and complete types
- First occurrence: `S_`
- Subsequent: base-36 encoding (`S0_`, `S1_`, ..., `S9_`, `SA_`, ..., `SZ_`, `S10_`, ...)

```mermaid
graph LR
    subgraph "Itanium Substitution Example"
        first["First: test_namespace::foo*"]
        encoding1["PN14test_namespace3fooE"]
        
        second["Second: test_namespace::bar*"]
        encoding2["PNS_3barE"]
        
        third["Third: test_namespace::foo*"]
        encoding3["S0_"]
    end
    
    first --> encoding1
    second --> encoding2
    encoding2 -.substitute 'test_namespace'.-> second
    third --> encoding3
    encoding3 -.substitute entire type.-> third
```

Sources: [src/CPlusPlusMangle.cpp:378-426]()

**CV-Qualifiers and Pointers:**
- `K` - const
- `V` - volatile  
- `r` - restrict
- `P` - pointer
- `R` - lvalue reference (`&`)
- `O` - rvalue reference (`&&`)

Applied right-to-left: `PKi` = `int * const` (const pointer to int)

Sources: [src/CPlusPlusMangle.cpp:428-468]()

### Windows Mangling

Windows uses a different mangling scheme with distinct syntax and substitution rules.

**Basic Structure:**
- `\001?` - Prefix (octal 001 + '?')
- Name and namespace encoding with `@` separators
- `@@` - End of qualified name
- `YA` - Calling convention marker
- Return type, then argument types
- `@Z` or `Z` - Terminator

**Type Encoding Table:**

| Halide Type | Windows 32-bit | Windows 64-bit | Notes |
|-------------|----------------|----------------|-------|
| `UInt(1)` | `_N` | `_N` | bool |
| `Int(8)` | `C` | `C` | char |
| `UInt(8)` | `E` | `E` | unsigned char |
| `Int(16)` | `F` | `F` | short |
| `UInt(16)` | `G` | `G` | unsigned short |
| `Int(32)` | `H` | `H` | int |
| `UInt(32)` | `I` | `I` | unsigned int |
| `Int(64)` | `_J` | `_J` | int64 |
| `UInt(64)` | `_K` | `_K` | uint64 |
| `Float(32)` | `M` | `M` | float |
| `Float(64)` | `N` | `N` | double |

Sources: [src/CPlusPlusMangle.cpp:85-116](), [src/CPlusPlusMangle.cpp:236-281]()

**Pointer and CV Qualifiers:**

Qualifiers are encoded based on whether they're on pointer targets or values:

| Modifiers | Non-Pointer | Pointer (32-bit) | Pointer (64-bit) |
|-----------|-------------|------------------|------------------|
| None | `A` | `PA` | `PEA` |
| const | `B` | `QA` | `QEAB` |
| volatile | `C` | `RA` | `REA` |
| const volatile | `D` | `SA` | `SEAD` |
| restrict pointer | N/A | `PAI` | `PEAI` |

The 64-bit encoding includes `E` to indicate extended pointers.

Sources: [src/CPlusPlusMangle.cpp:118-197]()

**Substitution Rules:**

Windows uses digit substitutions (0-9) for the first 10 repeated types:
- First occurrence: full type encoding
- 2nd through 11th repeated: single digit `0` through `9`
- After 10 types: full encoding again (no further substitution)

Sources: [src/CPlusPlusMangle.cpp:49-83]()

**Example:**
```
foo::bar::test_function(int, halide_buffer_t*, halide_buffer_t*)
↓
\001?test_function@bar@foo@@YAHHPAUhalide_buffer_t@@0@Z
                                    ^                  ^
                                    |                  |
                                    first occurrence   substitution '0'
```

Sources: [src/CPlusPlusMangle.cpp:283-316]()

---

## Type Checking and Conversion

### Type Compatibility

```mermaid
graph TB
    subgraph "Type Conversion Checks"
        can_represent["Type::can_represent(Type other)"]
        check_lanes{{"lanes() == other.lanes()?"}}
        check_code{{"Same type family?"}}
        check_bits{{"Sufficient bits?"}}
    end
    
    subgraph "Value Representation"
        can_rep_int["can_represent(int64_t)"]
        can_rep_uint["can_represent(uint64_t)"]
        can_rep_double["can_represent(double)"]
        range_check["Check if value fits<br/>in type's range"]
        cast_check["Round-trip cast test<br/>for float types"]
    end
    
    subgraph "ConstantInterval Support"
        can_rep_interval["can_represent(ConstantInterval)"]
        check_bounded{{"interval.is_bounded()?"}}
        check_min_max["can_represent(min)<br/>can_represent(max)"]
    end
    
    can_represent --> check_lanes
    check_lanes -->|Yes| check_code
    check_code -->|Yes| check_bits
    
    can_rep_int --> range_check
    can_rep_uint --> range_check
    can_rep_double --> range_check
    can_rep_double --> cast_check
    
    can_rep_interval --> check_bounded
    check_bounded -->|Yes| check_min_max
```

Sources: [src/Type.cpp:103-223](), [src/Type.h:506-518]()

**Type Compatibility Rules:**

The `can_represent()` method determines if one type can losslessly represent values from another:

| Source → Target | Rules |
|-----------------|-------|
| Int → Int | `other.bits() <= bits()` |
| UInt → Int | `other.bits() < bits()` (sign bit needed) |
| UInt → UInt | `other.bits() <= bits()` |
| Int/UInt → Float | Based on bits: Float(64) represents up to 32-bit ints, Float(32) up to 16-bit, Float(16) up to 8-bit |
| Float → Float | `other.bits() <= bits()` and not bfloat |
| BFloat → Float | `bits() > other.bits()` |

Sources: [src/Type.cpp:103-129]()

### Buffer Type Integration

```mermaid
graph TB
    subgraph "Runtime Buffer Structure"
        halide_buffer_t["halide_buffer_t"]
        host["host: uint8_t*"]
        device["device: uint64_t"]
        device_interface["device_interface: halide_device_interface_t*"]
        type_field["type: halide_type_t"]
        dimensions["dimensions: int32_t"]
        dim_array["dim: halide_dimension_t*"]
        flags["flags: uint64_t"]
    end
    
    subgraph "Buffer&lt;T&gt; Wrapper"
        Buffer["Halide::Buffer&lt;T, Dims&gt;"]
        contents["contents: IntrusivePtr&lt;BufferContents&gt;"]
        BufferContents["BufferContents"]
        runtime_buffer["buf: Runtime::Buffer&lt;&gt;"]
    end
    
    subgraph "Type Checking"
        static_halide_type["static_halide_type()<br/>compile-time"]
        has_static_type["has_static_halide_type<br/>constexpr bool"]
        type_method["type() const<br/>runtime type query"]
        assert_can_convert["assert_can_convert_from&lt;T2&gt;()"]
    end
    
    halide_buffer_t --> host
    halide_buffer_t --> device
    halide_buffer_t --> device_interface
    halide_buffer_t --> type_field
    halide_buffer_t --> dimensions
    halide_buffer_t --> dim_array
    halide_buffer_t --> flags
    
    Buffer --> contents
    contents --> BufferContents
    BufferContents --> runtime_buffer
    runtime_buffer -.wraps.-> halide_buffer_t
    
    Buffer --> static_halide_type
    Buffer --> has_static_type
    Buffer --> type_method
    Buffer --> assert_can_convert
    
    type_method -.queries.-> type_field
```

Sources: [src/Buffer.h:110-624](), [src/runtime/HalideBuffer.h:219-268]()

**Buffer Type Checking:**

Buffers perform both compile-time and runtime type checking:

- `Buffer<float>` - Statically typed, compile-time checking
- `Buffer<void>` / `Buffer<>` - Dynamically typed, runtime checking
- `Buffer<const T>` - Read-only buffer wrapper
- Static dimensionality: `Buffer<T, 2>` enforces 2D at compile time
- Dynamic dimensionality: `Buffer<T, AnyDims>` checks at runtime

Sources: [src/Buffer.h:121-154](), [src/runtime/HalideBuffer.h:260-268]()

---

## Integration with Compilation Pipeline

### Type Information Flow

```mermaid
graph TB
    subgraph "Frontend (User Code)"
        Func["Func/Generator"]
        Input_Output["Input&lt;Buffer&lt;T&gt;&gt;<br/>Output&lt;Buffer&lt;T&gt;&gt;"]
        Param["Param&lt;T*&gt; for handle types"]
    end
    
    subgraph "IR Construction"
        Expr["Expr with Type"]
        Call["Call node"]
        Load_Store["Load/Store nodes"]
        type_checking["Type checking in IR construction"]
    end
    
    subgraph "Lowering"
        ScheduleFunctions["Schedule functions"]
        InjectHostDeviceBufferCopies["Inject buffer copies"]
        type_coercion["Type coercion and casting"]
    end
    
    subgraph "Code Generation"
        CodeGen_LLVM["CodeGen_LLVM::codegen(Type)"]
        llvm_type["llvm_type_of(Type)"]
        extern_call["Emit extern function call<br/>with mangled name"]
    end
    
    subgraph "Runtime"
        halide_buffer_t_runtime["halide_buffer_t in memory"]
        type_validation["Runtime type validation"]
    end
    
    Func --> Expr
    Input_Output --> Expr
    Param --> Call
    
    Expr --> type_checking
    Call --> type_checking
    Load_Store --> type_checking
    
    type_checking --> ScheduleFunctions
    ScheduleFunctions --> InjectHostDeviceBufferCopies
    InjectHostDeviceBufferCopies --> type_coercion
    
    type_coercion --> CodeGen_LLVM
    CodeGen_LLVM --> llvm_type
    CodeGen_LLVM --> extern_call
    extern_call -.uses.-> cplusplus_function_mangled_name
    
    llvm_type --> halide_buffer_t_runtime
    extern_call --> type_validation
```

Sources: [src/Type.h:1-579](), [src/CPlusPlusMangle.cpp:618-626]()

### Type Conversion in C++ Backend

When generating C++ source code, `type_to_c_type()` converts Halide types to C/C++ type strings:

| Type | C Output | C++ Output (with handle info) |
|------|----------|-------------------------------|
| `Int(32)` | `int32_t` | `int32_t` |
| `UInt(1)` | `bool` | `bool` |
| `Float(32, 4)` | `float4` | `float4` |
| `Handle()` | `void *` | `void *` |
| `type_of<std::string*>()` | `void *` | `::std::string *` |
| `type_of<const MyStruct*>()` | `void *` | `::MyNamespace::MyStruct const *` |

The C backend simplifies handle types to `void*` when namespaces or classes are involved, as C doesn't support these constructs. The C++ backend preserves full type information for better type safety.

Sources: [src/Type.cpp:247-349]()

### External Function Declaration

When calling external C++ functions, Halide generates properly mangled names:

```cpp
// User declares external function:
ExternFuncArgument buf_arg = ImageParam(...);
Func f("result");
f(x, y) = External::call<int32_t>(
    "my_namespace::my_function",
    buf_arg, 
    x, y
);

// Halide generates during codegen:
// Linux/macOS: _ZN12my_namespace11my_functionEP15halide_buffer_tii
// Windows 64:  ?my_function@my_namespace@@YAHPEAUH15halide_buffer_t@@HH@Z
```

This enables type-safe linkage: if the external library's function signature doesn't match, the linker will report an undefined symbol error with the mangled name, rather than causing runtime undefined behavior.

Sources: [src/CPlusPlusMangle.cpp:1-626](), [src/CPlusPlusMangle.h:20-28]()

---

## Summary

Halide's type system provides:

1. **Runtime Type Representation**: Compact `halide_type_t` structure with code, bits, and lanes
2. **Compiler Type Class**: Rich `Type` interface with type queries, conversions, and bounds
3. **Handle Type System**: Full C++ type information for pointers, references, and composite types
4. **Platform-Specific Mangling**: Itanium ABI (Linux, macOS, Unix) and Windows name mangling
5. **Type Safety**: Compile-time and runtime checking for buffers and external functions
6. **Extensibility**: User-defined handle types via `HALIDE_DECLARE_EXTERN_*` macros

The type system serves as the foundation for type checking throughout the compilation pipeline, from frontend API through IR construction, lowering, and code generation, ensuring type-safe execution and linkage with external code.

Sources: [src/Type.h:1-579](), [src/Type.cpp:1-352](), [src/CPlusPlusMangle.cpp:1-626](), [src/CPlusPlusMangle.h:1-36](), [src/Buffer.h:1-628](), [src/runtime/HalideBuffer.h:1-3389]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AlignLoads.cpp](src/AlignLoads.cpp)
- [src/AlignLoads.h](src/AlignLoads.h)
- [src/CodeGen_ARM.cpp](src/CodeGen_ARM.cpp)
- [src/CodeGen_C.cpp](src/CodeGen_C.cpp)
- [src/CodeGen_C.h](src/CodeGen_C.h)
- [src/CodeGen_D3D12Compute_Dev.cpp](src/CodeGen_D3D12Compute_Dev.cpp)
- [src/CodeGen_D3D12Compute_Dev.h](src/CodeGen_D3D12Compute_Dev.h)
- [src/CodeGen_GPU_Dev.cpp](src/CodeGen_GPU_Dev.cpp)
- [src/CodeGen_GPU_Dev.h](src/CodeGen_GPU_Dev.h)
- [src/CodeGen_Hexagon.cpp](src/CodeGen_Hexagon.cpp)
- [src/CodeGen_Internal.cpp](src/CodeGen_Internal.cpp)
- [src/CodeGen_Internal.h](src/CodeGen_Internal.h)
- [src/CodeGen_LLVM.cpp](src/CodeGen_LLVM.cpp)
- [src/CodeGen_LLVM.h](src/CodeGen_LLVM.h)
- [src/CodeGen_Metal_Dev.cpp](src/CodeGen_Metal_Dev.cpp)
- [src/CodeGen_Metal_Dev.h](src/CodeGen_Metal_Dev.h)
- [src/CodeGen_OpenCL_Dev.cpp](src/CodeGen_OpenCL_Dev.cpp)
- [src/CodeGen_OpenCL_Dev.h](src/CodeGen_OpenCL_Dev.h)
- [src/CodeGen_PTX_Dev.cpp](src/CodeGen_PTX_Dev.cpp)
- [src/CodeGen_PTX_Dev.h](src/CodeGen_PTX_Dev.h)
- [src/CodeGen_Vulkan_Dev.cpp](src/CodeGen_Vulkan_Dev.cpp)
- [src/CodeGen_WebGPU_Dev.cpp](src/CodeGen_WebGPU_Dev.cpp)
- [src/CodeGen_X86.cpp](src/CodeGen_X86.cpp)
- [src/FuseGPUThreadLoops.cpp](src/FuseGPUThreadLoops.cpp)
- [src/HexagonAlignment.h](src/HexagonAlignment.h)
- [src/HexagonOptimize.cpp](src/HexagonOptimize.cpp)
- [src/HexagonOptimize.h](src/HexagonOptimize.h)
- [src/IR.cpp](src/IR.cpp)
- [src/IR.h](src/IR.h)
- [src/IROperator.cpp](src/IROperator.cpp)
- [src/IROperator.h](src/IROperator.h)
- [src/IRPrinter.cpp](src/IRPrinter.cpp)
- [src/IRPrinter.h](src/IRPrinter.h)
- [src/runtime/hvx_128.ll](src/runtime/hvx_128.ll)
- [src/runtime/ptx_dev.ll](src/runtime/ptx_dev.ll)
- [test/correctness/metal_precompiled_shaders.cpp](test/correctness/metal_precompiled_shaders.cpp)
- [test/correctness/vector_shuffle.cpp](test/correctness/vector_shuffle.cpp)

</details>



This page documents Halide's code generation system, which transforms optimized Halide IR into executable code for various target platforms. Code generation is the final phase of the Halide compilation pipeline, after scheduling and optimization passes have been applied to the IR.

For information about IR generation and optimization, see [IR and Optimization](#4).

## Architecture Overview

Halide employs a multi-layered approach to code generation, allowing it to target a diverse range of platforms while sharing common infrastructure.

```mermaid
flowchart TD
    subgraph "Input"
        HalideIR["Halide IR"]
    end

    subgraph "Code Generation Layer"
        CodeGen_LLVM["CodeGen_LLVM"]
        CodeGen_C["CodeGen_C"]
        
        subgraph "LLVM Target-Specific"
            CodeGen_X86["CodeGen_X86"]
            CodeGen_ARM["CodeGen_ARM"]
            CodeGen_Hexagon["CodeGen_Hexagon"]
            CodeGen_RISCV["CodeGen_RISCV"]
            CodeGen_WebAssembly["CodeGen_WebAssembly"]
        end
        
        subgraph "GPU-Specific"
            CodeGen_PTX_Dev["CodeGen_PTX_Dev (CUDA)"]
            CodeGen_OpenCL_Dev["CodeGen_OpenCL_Dev"]
            CodeGen_Metal_Dev["CodeGen_Metal_Dev"]
            CodeGen_D3D12Compute_Dev["CodeGen_D3D12Compute_Dev"]
        end
    end

    subgraph "Output Formats"
        LLVM_IR["LLVM IR"]
        C_Code["C/C++ Code"]
        GPU_Code["GPU Code (CUDA, OpenCL, etc.)"]
    end

    subgraph "Final Output"
        JIT["JIT-Compiled Code"]
        ObjectFiles["Object Files"]
        StaticLib["Static Library"]
        Assembly["Assembly"]
    end

    HalideIR --> CodeGen_LLVM
    HalideIR --> CodeGen_C
    HalideIR --> GPU-Specific

    CodeGen_LLVM --> CodeGen_X86
    CodeGen_LLVM --> CodeGen_ARM
    CodeGen_LLVM --> CodeGen_Hexagon
    CodeGen_LLVM --> CodeGen_RISCV
    CodeGen_LLVM --> CodeGen_WebAssembly

    CodeGen_X86 --> LLVM_IR
    CodeGen_ARM --> LLVM_IR
    CodeGen_Hexagon --> LLVM_IR
    CodeGen_RISCV --> LLVM_IR
    CodeGen_WebAssembly --> LLVM_IR

    CodeGen_C --> C_Code
    GPU-Specific --> GPU_Code

    LLVM_IR --> JIT
    LLVM_IR --> ObjectFiles
    LLVM_IR --> StaticLib
    LLVM_IR --> Assembly
    
    classDef primary fill:#f9f,stroke:#333,stroke-width:1px;
    class CodeGen_LLVM,CodeGen_C,LLVM_IR,ObjectFiles,JIT primary;
```

Sources: [src/CodeGen_LLVM.cpp:38-44](), [src/CodeGen_C.cpp:18-25](), [src/CodeGen_X86.cpp:13-28](), [src/CodeGen_ARM.cpp:21-37](), [src/CodeGen_Hexagon.cpp:21-33](), [src/CodeGen_PTX_Dev.cpp:25-32](), [src/CodeGen_OpenCL_Dev.cpp:21-32](), [src/CodeGen_Metal_Dev.cpp:11-24](), [src/CodeGen_D3D12Compute_Dev.cpp:20-30]()

## LLVM-Based Code Generation

The majority of Halide's code generation flows through the LLVM infrastructure. LLVM provides optimization passes, target-specific code generation, and JIT compilation capabilities.

### The CodeGen_LLVM Base Class

`CodeGen_LLVM` is the abstract base class for all LLVM-based code generators. It implements the `IRVisitor` interface to traverse Halide IR and convert it to LLVM IR.

```mermaid
classDiagram
    IRVisitor <|-- CodeGen_LLVM
    CodeGen_LLVM <|-- CodeGen_Posix
    CodeGen_Posix <|-- CodeGen_X86
    CodeGen_Posix <|-- CodeGen_ARM
    CodeGen_Posix <|-- CodeGen_Hexagon
    CodeGen_Posix <|-- CodeGen_WebAssembly
    CodeGen_Posix <|-- CodeGen_RISCV

    class IRVisitor {
        +visit(Expr)
        +visit(Stmt)
    }
    
    class CodeGen_LLVM {
        -context: llvm::LLVMContext*
        -module: std::unique_ptr<llvm::Module>
        -builder: std::unique_ptr<llvm::IRBuilder>
        -function: llvm::Function*
        +compile(Module): std::unique_ptr<llvm::Module>
        +optimize_module()
        #visit(Add)
        #visit(Sub)
        #visit(Mul)
        #visit(Div)
        #visit(For)
        #visit(If)
        #visit(Store)
        #visit(Load)
    }
    
    class CodeGen_Posix {
        +compile_to_object_file()
        +compile_to_assembly()
        +compile_to_bitcode()
    }
    
    class CodeGen_X86 {
        -mcpu_target(): string
        -mattrs(): string
        +visit(Call)
    }
    
    class CodeGen_ARM {
        -mcpu_target(): string
        -mattrs(): string
        +visit(Call)
    }
```

Sources: [src/CodeGen_LLVM.h:59-90](), [src/CodeGen_X86.cpp:71-107](), [src/CodeGen_ARM.cpp:138-189](), [src/CodeGen_Hexagon.cpp:34-72]()

### Core Compilation Process

The main compilation flow is implemented in the `compile` method of `CodeGen_LLVM`:

```mermaid
flowchart TD
    Module["Halide Module"] --> Init["Initialize Module"]
    Init --> CompileBuf["Compile Buffers"]
    CompileBuf --> DeclFuncs["Declare Functions"]
    DeclFuncs --> CompileFuncs["Compile Functions"]
    CompileFuncs --> VerifyMod["Verify Module"]
    VerifyMod --> OptimizeMod["Optimize Module"]
    OptimizeMod --> ReturnMod["Return LLVM Module"]

    CompileFuncs --> BeginFunc["Begin Function"]
    BeginFunc --> IRvisitor["Visit IR Nodes"]
    IRvisitor --> EndFunc["End Function"]
    EndFunc --> CompileFuncs

    IRvisitor --> Visit_Add["Visit Add"]
    IRvisitor --> Visit_Load["Visit Load"]
    IRvisitor --> Visit_Store["Visit Store"]
    IRvisitor --> Visit_For["Visit For"]
    IRvisitor --> Visit_Call["Visit Call"]
```

Sources: [src/CodeGen_LLVM.cpp:456-602]()

Key methods in the compilation process include:

1. `compile()`: The main entry point that processes a Halide module and returns an LLVM module.
2. `compile_buffer()`: Compiles buffer definitions into global variables.
3. `compile_func()`: Compiles Halide functions into LLVM functions.
4. `visit()` methods: Implement the `IRVisitor` interface to convert each Halide IR node type.
5. `optimize_module()`: Applies LLVM optimization passes to the generated code.

### Target-Specific Code Generation

Halide supports multiple CPU architectures through target-specific code generators that extend the base `CodeGen_LLVM` class:

| Code Generator | Target Architecture | Features |
|----------------|---------------------|----------|
| CodeGen_X86    | x86, x86-64        | SSE, AVX, AVX2, AVX512 |
| CodeGen_ARM    | ARM, AArch64       | NEON, SVE |
| CodeGen_Hexagon| Qualcomm Hexagon DSP | HVX |
| CodeGen_RISCV  | RISC-V             | Vector extensions |
| CodeGen_WebAssembly | WebAssembly   | SIMD |

Each target-specific code generator:
- Overrides methods to utilize architecture-specific instructions
- Implements pattern-matching for intrinsics
- Handles vector operations efficiently

Sources: [src/CodeGen_X86.cpp:113-116](), [src/CodeGen_ARM.cpp:239-241](), [src/CodeGen_Hexagon.cpp:129-142](), [src/CodeGen_RISCV.cpp]()

## GPU Code Generation

GPU code generation follows a different path from CPU code generation, as most GPU platforms require code in specific languages rather than direct machine code.

```mermaid
flowchart TD
    HalideIR["Halide IR"] --> FuseGPULoops["FuseGPUThreadLoops"]
    FuseGPULoops --> CanonicalizeGPU["CanonicalizeGPUVars"]
    
    CanonicalizeGPU --> PTX["CodeGen_PTX_Dev\n(CUDA)"]
    CanonicalizeGPU --> OpenCL["CodeGen_OpenCL_Dev"]
    CanonicalizeGPU --> Metal["CodeGen_Metal_Dev"]
    CanonicalizeGPU --> D3D12["CodeGen_D3D12Compute_Dev"]
    
    PTX --> PTX_Code["PTX Assembly"]
    OpenCL --> OpenCL_Code["OpenCL C Code"]
    Metal --> Metal_Code["Metal Shader Code"]
    D3D12 --> HLSL_Code["HLSL Compute Shader"]
    
    PTX_Code --> NVPTX["NVPTX Backend"]
    OpenCL_Code --> OpenCL_Runtime["OpenCL Runtime Compilation"]
    Metal_Code --> Metal_Runtime["Metal Runtime Compilation"]
    HLSL_Code --> D3D12_Runtime["D3D12 Runtime Compilation"]
    
    NVPTX --> GPU_Execution["GPU Execution"]
    OpenCL_Runtime --> GPU_Execution
    Metal_Runtime --> GPU_Execution
    D3D12_Runtime --> GPU_Execution
```

Sources: [src/FuseGPUThreadLoops.cpp:1-18](), [src/CodeGen_PTX_Dev.cpp:37-106](), [src/CodeGen_OpenCL_Dev.cpp:30-56](), [src/CodeGen_Metal_Dev.cpp:24-26](), [src/CodeGen_D3D12Compute_Dev.cpp:30-56]()

### GPU Compilation Process

The GPU code generation process includes:

1. Pre-processing the IR with `FuseGPUThreadLoops` and `CanonicalizeGPUVars`
2. Translating GPU-specific constructs to the target GPU language
3. Generating host-side code to compile and launch the GPU kernels
4. Implementing memory transfers between host and device

Each GPU backend has its own class that handles the specifics of the target platform:

| Backend | Target | Output | 
|---------|--------|--------|
| CodeGen_PTX_Dev | NVIDIA CUDA | PTX assembly |
| CodeGen_OpenCL_Dev | OpenCL | OpenCL C |
| CodeGen_Metal_Dev | Apple Metal | Metal Shading Language |
| CodeGen_D3D12Compute_Dev | D3D12 Compute | HLSL Compute Shader |

Sources: [src/CodeGen_PTX_Dev.cpp:133-222](), [src/CodeGen_OpenCL_Dev.cpp:112-175]()

## C/C++ Code Generation

In addition to LLVM and GPU backends, Halide can generate C/C++ code through the `CodeGen_C` class. This is useful for:

1. Targets without LLVM support
2. Integration with existing C/C++ codebases
3. Debugging or educational purposes

The `CodeGen_C` class extends `IRPrinter` and converts Halide IR directly to C/C++ code:

```mermaid
classDiagram
    IRPrinter <|-- CodeGen_C
    CodeGen_C <|-- CodeGen_GPU_C
    CodeGen_GPU_C <|-- CodeGen_OpenCL_C
    CodeGen_GPU_C <|-- CodeGen_Metal_C
    CodeGen_GPU_C <|-- CodeGen_D3D12Compute_C
    
    class IRPrinter {
        +print(Expr)
        +print(Stmt)
    }
    
    class CodeGen_C {
        -target: Target
        -out: std::ostream
        +compile(Module)
        +print_type(Type)
        +print_name(string)
        #visit(Add)
        #visit(Mul)
        #visit(For)
        #visit(Load)
        #visit(Store)
    }
    
    class CodeGen_GPU_C {
        #print_gpu_name(string)
        #visit(For)
    }
```

Sources: [src/CodeGen_C.h:27-51](), [src/CodeGen_C.cpp:189-262](), [src/CodeGen_OpenCL_Dev.cpp:59-105]()

### C/C++ Output Types

`CodeGen_C` can generate different types of C/C++ output:

| Output Type | Purpose |
|-------------|---------|
| Header (.h) | Declarations for external code to use |
| Implementation (.c/.cpp) | Function definitions |
| ExternDecl | Minimal declarations for foreign function interfaces |

The C/C++ backend also handles:
- Type conversion between Halide and C/C++ types
- Vector code generation with platform-specific intrinsics
- Memory layout and addressing
- Function argument passing and return values

Sources: [src/CodeGen_C.cpp:264-318](), [src/CodeGen_C.cpp:374-404]()

## JIT Compilation

The JIT (Just-In-Time) compilation system allows Halide to compile and execute code at runtime. This is essential for AOT (Ahead-Of-Time) use cases, autotuning, and interactive development.

```mermaid
flowchart TD
    HalideFunc["Halide Func"] --> LowerPipeline["Lower Pipeline"]
    LowerPipeline --> GenerateLLVM["Generate LLVM IR"]
    GenerateLLVM --> JITCompile["JIT Compile\n(JITModule)"]
    JITCompile --> GetFuncPtr["Get Function Pointers"]
    GetFuncPtr --> Execute["Execute"]
    
    JITCompile --> AllocateBuffer["Allocate Runtime Buffers"]
    AllocateBuffer --> Execute
    
    subgraph JITModule
        CompileModule["Compile Module"]
        AddSymbol["Add Symbol"]
        GetSymbol["Get Symbol"]
        GetCost["Get Symbol Cost"]
    end
    
    JITCompile --> CompileModule
    GetFuncPtr --> GetSymbol
```

Sources: [src/JITModule.cpp:28-48](), [src/JITModule.h](), [src/JITModule.cpp:127-222]()

The `JITModule` class:
1. Manages compiled code and its dependencies
2. Provides symbol lookup for function pointers
3. Handles runtime memory allocation and deallocation
4. Supports multiple architectures including x86, ARM, and WASM

Sources: [src/JITModule.cpp:631-730]()

## Code Generation Output

The final output of code generation depends on the target and usage requirements:

### LLVM Output

LLVM-based code generation can produce:

| Output Type | Description | Use Case |
|-------------|-------------|----------|
| Object Files (.o) | Machine code with relocations | Static linking |
| Static Libraries (.a/.lib) | Collection of object files | Distribution |
| Dynamic Libraries (.so/.dll) | Shared libraries | Runtime loading |
| Assembly (.s) | Human-readable assembly | Debugging, analysis |
| LLVM Bitcode (.bc) | LLVM's intermediate format | Cross-compilation |
| JIT Compiled Code | In-memory executable code | Immediate execution |

Sources: [src/LLVM_Output.cpp:657-734](), [src/CodeGen_LLVM.cpp:584-602]()

### Non-LLVM Output

Non-LLVM code generators produce:

| Backend | Output | Format |
|---------|--------|--------|
| CodeGen_C | C/C++ code | Text files |
| CodeGen_PTX_Dev | PTX assembly | Text files |
| CodeGen_OpenCL_Dev | OpenCL C | Text files |
| CodeGen_Metal_Dev | Metal Shading Language | Text files |
| CodeGen_D3D12Compute_Dev | HLSL | Text files |

## Target-Specific Optimizations

Each code generator implements target-specific optimizations and instruction mappings:

### X86-Specific

- AVX/AVX2/AVX512 vectorization
- SSE intrinsics mapping
- x86 shuffle optimization

Sources: [src/CodeGen_X86.cpp:131-298]()

### ARM-Specific

- NEON and SVE vector instructions
- Advanced SIMD operations
- Fused multiply-add operations

Sources: [src/CodeGen_ARM.cpp:246-284]()

### Hexagon-Specific

- HVX vector operations
- Hexagon intrinsics
- Alignment optimization for vector loads

Sources: [src/CodeGen_Hexagon.cpp:538-582](), [src/HexagonOptimize.cpp:138-206](), [src/AlignLoads.cpp]()

### GPU-Specific

- Thread and block mapping
- Shared memory optimization
- Vectorization for GPU architectures

Sources: [src/FuseGPUThreadLoops.cpp:318-473](), [src/CodeGen_PTX_Dev.cpp:254-290]()

## Summary

Halide's code generation system provides a flexible and extensible framework for targeting a wide range of hardware platforms, from CPUs to GPUs and specialized accelerators. The multi-layered approach allows for sharing common code generation logic while enabling target-specific optimizations.

For more details on specific components:
- For LLVM IR optimization, see [Simplification Pipeline](#4.2)
- For GPU programming model, see [GPU Backends](#7.1)
- For runtime functionality, see [Runtime Architecture](#2.1)

Sources: [src/CodeGen_LLVM.cpp](), [src/JITModule.cpp](), [src/LLVM_Output.cpp]()

---

# Page: LLVM Backend Base

# LLVM Backend Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AlignLoads.cpp](src/AlignLoads.cpp)
- [src/AlignLoads.h](src/AlignLoads.h)
- [src/CodeGen_ARM.cpp](src/CodeGen_ARM.cpp)
- [src/CodeGen_Hexagon.cpp](src/CodeGen_Hexagon.cpp)
- [src/CodeGen_Internal.cpp](src/CodeGen_Internal.cpp)
- [src/CodeGen_Internal.h](src/CodeGen_Internal.h)
- [src/CodeGen_LLVM.cpp](src/CodeGen_LLVM.cpp)
- [src/CodeGen_LLVM.h](src/CodeGen_LLVM.h)
- [src/CodeGen_PTX_Dev.cpp](src/CodeGen_PTX_Dev.cpp)
- [src/CodeGen_X86.cpp](src/CodeGen_X86.cpp)
- [src/HexagonAlignment.h](src/HexagonAlignment.h)
- [src/HexagonOptimize.cpp](src/HexagonOptimize.cpp)
- [src/HexagonOptimize.h](src/HexagonOptimize.h)
- [src/runtime/hvx_128.ll](src/runtime/hvx_128.ll)

</details>



The `CodeGen_LLVM` class is the base class for all LLVM-based code generators in Halide. It provides the core functionality for translating Halide IR to LLVM IR, managing LLVM modules and contexts, and defining the interface that architecture-specific backends extend.

## Overview

`CodeGen_LLVM` serves as the foundation for Halide's LLVM code generation infrastructure. It implements the visitor pattern to traverse Halide IR and generate corresponding LLVM instructions. Architecture-specific code generators (x86, ARM, Hexagon, etc.) inherit from this base class to add target-specific optimizations and intrinsic mappings.

**CodeGen_LLVM Position in the Compilation Pipeline**
```mermaid
flowchart TD
    LoweredIR["Lowered Halide IR"] --> compile["CodeGen_LLVM::compile(Module)"]
    compile --> init_codegen["init_codegen()"]
    init_codegen --> translate["IR Translation<br/>(Visitor Pattern)"]
    translate --> llvm_ir["LLVM IR Module"]
    llvm_ir --> optimize["optimize_module()"]
    optimize --> output["finish_codegen()"]
    output --> result["std::unique_ptr<llvm::Module>"]
```

Sources: [src/CodeGen_LLVM.h:60-66](), [src/CodeGen_LLVM.cpp:502-648]()

## Class Architecture

`CodeGen_LLVM` extends `IRVisitor` to traverse Halide IR nodes and generate LLVM instructions. The class hierarchy provides a clean separation between common LLVM functionality and architecture-specific optimizations.

**Class Hierarchy and Key Members**
```mermaid
classDiagram
    class IRVisitor {
        <<interface>>
        +visit(Expr)*
        +visit(Stmt)*
    }
    
    class CodeGen_LLVM {
        #llvm::Module* module
        #llvm::Function* function
        #llvm::LLVMContext* context
        #llvm::IRBuilder* builder
        #Target target
        +compile(Module) unique_ptr~llvm::Module~
        +new_for_target(Target, LLVMContext)$ unique_ptr~CodeGen_LLVM~
        #compile_func(LoweredFunc, string, string)
        #init_module()
        #init_context()
        #optimize_module()
        #begin_func(...)
        #end_func(...)
        #mcpu_target()* string
        #mcpu_tune()* string
        #mattrs()* string
        #native_vector_bits()* int
    }
    
    class CodeGen_Posix {
        +visit(Call) override
    }
    
    class CodeGen_X86 {
        +mcpu_target() override
        +native_vector_bits() override
    }
    
    class CodeGen_ARM {
        +mcpu_target() override
        +native_vector_bits() override
    }
    
    class CodeGen_Hexagon {
        +mcpu_target() override
        +native_vector_bits() override
    }
    
    IRVisitor <|-- CodeGen_LLVM
    CodeGen_LLVM <|-- CodeGen_Posix
    CodeGen_Posix <|-- CodeGen_X86
    CodeGen_Posix <|-- CodeGen_ARM
    CodeGen_Posix <|-- CodeGen_Hexagon
```

Sources: [src/CodeGen_LLVM.h:60-243](), [src/CodeGen_X86.cpp:76-88](), [src/CodeGen_ARM.cpp:166-232](), [src/CodeGen_Hexagon.cpp:34-61]()

### Factory Method

The `new_for_target()` static method instantiates the appropriate code generator based on the target architecture:

```mermaid
flowchart LR
    Target --> new_for_target["CodeGen_LLVM::new_for_target()"]
    new_for_target --> check_arch{Target.arch}
    check_arch -->|"X86"| x86["new_CodeGen_X86(target)"]
    check_arch -->|"ARM"| arm["new_CodeGen_ARM(target)"]
    check_arch -->|"POWERPC"| ppc["new_CodeGen_PowerPC(target)"]
    check_arch -->|"Hexagon"| hex["new_CodeGen_Hexagon(target)"]
    check_arch -->|"WebAssembly"| wasm["new_CodeGen_WebAssembly(target)"]
    check_arch -->|"RISCV"| riscv["new_CodeGen_RISCV(target)"]
    
    x86 --> result["unique_ptr<CodeGen_LLVM>"]
    arm --> result
    ppc --> result
    hex --> result
    wasm --> result
    riscv --> result
```

Sources: [src/CodeGen_LLVM.cpp:205-223]()

## Module Initialization

Module initialization sets up the LLVM infrastructure required for code generation. This process occurs in multiple stages to prepare the code generator for translating Halide IR.

**Module Initialization Sequence**
```mermaid
flowchart TD
    start["CodeGen_LLVM Constructor"] --> initialize_llvm["initialize_llvm()<br/>(static, once)"]
    initialize_llvm --> InitTargets["Initialize LLVM Targets<br/>(X86, ARM, etc.)"]
    InitTargets --> InitParsers["Initialize ASM Parsers"]
    InitParsers --> InitPrinters["Initialize ASM Printers"]
    
    compile_start["compile(Module)"] --> init_codegen["init_codegen(name)"]
    init_codegen --> init_module["init_module()"]
    init_module --> init_context["init_context()"]
    
    init_context --> create_builder["Create IRBuilder"]
    create_builder --> define_types["Define LLVM Types<br/>(void_t, i1_t, i8_t, ...)"]
    define_types --> setup_metadata["Setup Metadata Nodes<br/>(branch weights, FP math)"]
    
    init_module --> get_initial["get_initial_module_for_target()"]
    get_initial["get_initial_module_for_target()"] --> add_module_flags["Add Module Flags<br/>(backtraces, mcpu, mattrs)"]
    add_module_flags --> lookup_types["Lookup Runtime Types<br/>(halide_buffer_t, etc.)"]
```

Sources: [src/CodeGen_LLVM.cpp:225-260](), [src/CodeGen_LLVM.cpp:262-286](), [src/CodeGen_LLVM.cpp:288-293](), [src/CodeGen_LLVM.cpp:390-461]()

### LLVM Target Initialization

The `initialize_llvm()` static method ensures LLVM's target backends are initialized exactly once:

| Macro | Purpose |
|-------|---------|
| `InitializeNativeTarget()` | Initialize the host target |
| `InitializeNativeTargetAsmPrinter()` | Initialize assembly output for host |
| `InitializeNativeTargetAsmParser()` | Initialize assembly parsing for host |
| `Initialize*Target()` | Initialize each configured target (X86, ARM, etc.) |
| `Initialize*AsmParser()` | Initialize ASM parsers for each target |
| `Initialize*AsmPrinter()` | Initialize ASM printers for each target |

Sources: [src/CodeGen_LLVM.cpp:55-85](), [src/CodeGen_LLVM.cpp:225-260]()

### Context and Module Setup

The `init_context()` method creates core LLVM data structures:

```mermaid
flowchart TD
    init_context["init_context()"] --> builder["Create IRBuilder<br/>std::make_unique<IRBuilder<>>"]
    builder --> md_builder["Create MDBuilder"]
    md_builder --> branch_weights["Create Branch Weight Metadata<br/>very_likely_branch"]
    branch_weights --> fp_math["Create FP Math Metadata<br/>fast_fp_math_md, strict_fp_math_md"]
    fp_math --> types["Define Basic Types<br/>void_t, i1_t, i8_t, i16_t, i32_t, i64_t<br/>f16_t, f32_t, f64_t, ptr_t"]
    types --> clear_cache["Clear struct_type_recovery cache"]
```

The `init_module()` method retrieves a pre-configured module containing runtime declarations:

```mermaid
flowchart LR
    init_module["init_module()"] --> init_context_call["init_context()"]
    init_context_call --> get_initial["get_initial_module_for_target(target, context)"]
    get_initial --> module["module = unique_ptr<llvm::Module>"]
```

Sources: [src/CodeGen_LLVM.cpp:262-286](), [src/CodeGen_LLVM.cpp:288-293]()

### Target-Specific Metadata

The `init_codegen()` method adds target-specific metadata to the module:

| Module Flag | Type | Description |
|-------------|------|-------------|
| `halide_enable_backtraces` | int | Whether to enable backtrace support |
| `halide_use_soft_float_abi` | int | Whether to use soft-float ABI |
| `halide_mcpu_target` | string | CPU to target (mcpu_target()) |
| `halide_mcpu_tune` | string | CPU to tune for (mcpu_tune()) |
| `halide_mattrs` | string | Target attributes (mattrs()) |
| `halide_mabi` | string | Target ABI (mabi()) |
| `halide_use_pic` | int | Position-independent code flag |
| `halide_use_large_code_model` | int | Large code model flag |
| `halide_per_instruction_fast_math_flags` | int | Per-instruction FP math control |
| `halide_effective_vscale` | int | Effective vscale for scalable vectors (if non-zero) |

Sources: [src/CodeGen_LLVM.cpp:403-417]()

The method also looks up essential runtime types like `halide_buffer_t`, `halide_type_t`, and `halide_dimension_t`:

Sources: [src/CodeGen_LLVM.cpp:419-446]()

## IR to LLVM Translation

`CodeGen_LLVM` uses the visitor pattern to translate Halide IR to LLVM IR. The `compile()` method orchestrates the entire process, while individual `visit()` methods handle specific IR node types.

**Compilation Flow**
```mermaid
flowchart TD
    compile["compile(Module)"] --> any_strict["any_strict_float = module.any_strict_float()"]
    any_strict --> init["init_codegen(module.name())"]
    init --> buffers["Compile Embedded Buffers"]
    buffers --> declare["Declare All Functions"]
    
    declare --> for_each["For Each Function"]
    for_each --> compile_func["compile_func(f, simple_name, extern_name)"]
    
    compile_func --> begin_func["begin_func(linkage, simple_name, extern_name, args)"]
    begin_func --> create_bb["Create Entry BasicBlock"]
    create_bb --> setup_args["Setup Argument Symbol Table"]
    setup_args --> body_bb["Create Body BasicBlock"]
    
    body_bb --> visit_body["f.body.accept(this)<br/>(Visit IR Tree)"]
    visit_body --> end_func["end_func(args)"]
    
    end_func --> return_zero["CreateRet(0)"]
    return_zero --> verify_fn["verifyFunction()"]
    
    verify_fn --> next{More Functions?}
    next -->|Yes| for_each
    next -->|No| finish["finish_codegen()"]
    
    finish --> verify_mod["verifyModule()"]
    verify_mod --> optimize["optimize_module()"]
    optimize --> return_mod["return std::move(module)"]
```

Sources: [src/CodeGen_LLVM.cpp:502-629](), [src/CodeGen_LLVM.cpp:631-648](), [src/CodeGen_LLVM.cpp:650-686](), [src/CodeGen_LLVM.cpp:688-707]()

### Function Compilation

The `compile_func()` method handles compilation of individual Halide functions:

**Function Compilation Steps**
```mermaid
flowchart TD
    compile_func["compile_func(f, simple_name, extern_name)"] --> begin["begin_func(f.linkage, simple_name, extern_name, f.args)"]
    
    begin --> entry_block["Create Entry Block<br/>Set IRBuilder Insert Point"]
    entry_block --> arg_loop["For Each Argument"]
    arg_loop --> arg_check{Is Buffer?}
    arg_check -->|Yes| push_buffer["sym_push(arg.name + '.buffer', &llvm_arg)"]
    arg_check -->|No| push_scalar["sym_push(arg.name, llvm_arg)"]
    push_buffer --> arg_next{More Args?}
    push_scalar --> arg_next
    arg_next -->|Yes| arg_loop
    arg_next -->|No| body_block["Create Body Block<br/>Point IRBuilder to Body"]
    
    body_block --> msan_check{MSAN + OutputBuffer?}
    msan_check -->|Yes| register_msan["register_destructor(annotate_fn, buffer)"]
    msan_check -->|No| visit
    register_msan --> visit["f.body.accept(this)<br/>(Visit IR)"]
    
    visit --> warnings["Show One-Time Warnings"]
    warnings --> end["end_func(f.args)"]
    
    end --> return_inst["return_with_error_code(0)"]
    return_inst --> pop_args["Pop Arguments from Symbol Table"]
    pop_args --> verify["verifyFunction()"]
```

Sources: [src/CodeGen_LLVM.cpp:709-741](), [src/CodeGen_LLVM.cpp:650-686](), [src/CodeGen_LLVM.cpp:688-707]()

### Visitor Pattern for IR Translation

The visitor pattern allows `CodeGen_LLVM` to translate each IR node type to LLVM instructions. The base class provides default implementations for most node types, which subclasses can override:

| Method | Purpose |
|--------|---------|
| `visit(const IntImm *)` | Generate LLVM constant integer |
| `visit(const FloatImm *)` | Generate LLVM constant float |
| `visit(const StringImm *)` | Generate LLVM global string constant |
| `visit(const Cast *)` | Generate LLVM cast/conversion instructions |
| `visit(const Variable *)` | Look up value in symbol table |
| `visit(const Add *)` | Generate addition instruction |
| `visit(const Sub *)` | Generate subtraction instruction |
| `visit(const Mul *)` | Generate multiplication instruction |
| `visit(const Div *)` | Generate division instruction (with lowering) |
| `visit(const Load *)` | Generate load instruction |
| `visit(const Store *)` | Generate store instruction |
| `visit(const Call *)` | Generate function call or intrinsic |
| `visit(const For *)` | Generate loop structure |
| `visit(const IfThenElse *)` | Generate conditional branches |

Sources: [src/CodeGen_LLVM.h:244-494]()

## Target Machine Configuration

`CodeGen_LLVM` requires subclasses to implement several pure virtual methods that define target-specific compilation parameters. These methods are used throughout the compilation process to configure LLVM's target machine.

**Target Configuration Methods (Pure Virtual)**

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `mcpu_target()` | `std::string` | CPU to target (enables specific ISA features) |
| `mcpu_tune()` | `std::string` | CPU to tune for (optimization tuning without restricting ISA) |
| `mattrs()` | `std::string` | Target attributes/features (e.g., "+avx2,+fma") |
| `mabi()` | `std::string` | Target ABI specification |
| `use_soft_float_abi()` | `bool` | Whether to use software floating-point ABI |
| `use_pic()` | `bool` | Whether to generate position-independent code |
| `native_vector_bits()` | `int` | Natural SIMD width in bits for this target |
| `maximum_vector_bits()` | `int` | Maximum SIMD width (defaults to native_vector_bits()) |
| `target_vscale()` | `int` | Scalable vector vscale (0 = fixed-width vectors) |

Sources: [src/CodeGen_LLVM.h:110-151]()

**Target Configuration in Action**
```mermaid
flowchart TD
    init_codegen["init_codegen()"] --> add_flags["Add Module Flags"]
    add_flags --> mcpu_target_flag["module->addModuleFlag('halide_mcpu_target', mcpu_target())"]
    add_flags --> mcpu_tune_flag["module->addModuleFlag('halide_mcpu_tune', mcpu_tune())"]
    add_flags --> mattrs_flag["module->addModuleFlag('halide_mattrs', mattrs())"]
    add_flags --> mabi_flag["module->addModuleFlag('halide_mabi', mabi())"]
    add_flags --> pic_flag["module->addModuleFlag('halide_use_pic', use_pic())"]
    add_flags --> vscale_flag["module->addModuleFlag('halide_effective_vscale', target_vscale())"]
    
    make_tm["make_target_machine()"] --> read_flags["Read Module Flags"]
    read_flags --> TargetMachine["Create llvm::TargetMachine"]
    TargetMachine --> CodeGenOptions["Configure CodeGenOptions<br/>(based on flags)"]
```

Sources: [src/CodeGen_LLVM.cpp:403-417](), [src/CodeGen_Internal.cpp:94-122]()

### Type Upgrade Methods

The base class defines methods for transforming Halide types to target-appropriate types:

| Method | Purpose |
|--------|---------|
| `upgrade_type_for_arithmetic(Type)` | Type to use for arithmetic operations (e.g., promote i8 to i32) |
| `upgrade_type_for_storage(Type)` | Type to use for memory storage (e.g., convert f16 to i16) |
| `upgrade_type_for_argument_passing(Type)` | Type to use when passing arguments (combines both upgrades) |

These methods allow targets to control type promotion. For example, some targets may perform all 8-bit arithmetic as 32-bit operations.

Sources: [src/CodeGen_LLVM.h:154-163]()

## Common Utilities

`CodeGen_LLVM` provides several utility systems used throughout code generation:

### Symbol Table

The symbol table maps Halide variable names to LLVM values:

**Symbol Table Operations**
```mermaid
flowchart LR
    sym_push["sym_push(name, value)"] --> push_scope["Add to symbol_table Scope<llvm::Value*>"]
    push_scope --> hide_previous["Hide Previous Entries with Same Name"]
    
    sym_get["sym_get(name, must_succeed)"] --> lookup["symbol_table.get(name)"]
    lookup --> found{Found?}
    found -->|Yes| return_value["Return llvm::Value*"]
    found -->|No| check_must["must_succeed?"]
    check_must -->|Yes| error["Internal Error"]
    check_must -->|No| return_null["Return nullptr"]
    
    sym_pop["sym_pop(name)"] --> pop_scope["Remove from symbol_table"]
    pop_scope --> reveal_previous["Reveal Previous Entry"]
```

| Method | Purpose |
|--------|---------|
| `sym_push(name, value)` | Add a value to the symbol table, hiding previous entries |
| `sym_pop(name)` | Remove most recent entry for name, revealing previous |
| `sym_get(name, must_succeed)` | Look up a value; error if not found and must_succeed is true |
| `sym_exists(name)` | Check if name is in symbol table |

Sources: [src/CodeGen_LLVM.h:209-225]()

### Type System

LLVM type conversion and management:

**Type Conversion Flow**
```mermaid
flowchart TD
    halide_type["Halide::Type"] --> upgrade_storage["upgrade_type_for_storage()"]
    upgrade_storage --> upgrade_arithmetic["upgrade_type_for_arithmetic()"]
    upgrade_arithmetic --> llvm_type_of["llvm_type_of()"]
    llvm_type_of --> llvm_type["llvm::Type*"]
    
    llvm_type --> scalar_or_vector{Is Vector?}
    scalar_or_vector -->|Scalar| scalar_type["i8_t, i16_t, i32_t, i64_t<br/>f16_t, f32_t, f64_t, ptr_t"]
    scalar_or_vector -->|Fixed Vector| fixed_vector["llvm::FixedVectorType::get(element, lanes)"]
    scalar_or_vector -->|Scalable Vector| scalable_vector["llvm::ScalableVectorType::get(element, lanes)"]
```

Common LLVM types are cached in member variables:
- `void_t`, `i1_t`, `i8_t`, `i16_t`, `i32_t`, `i64_t`
- `f16_t`, `f32_t`, `f64_t`
- `ptr_t` (opaque pointer type)

Sources: [src/CodeGen_LLVM.h:230-241](), [src/CodeGen_LLVM.cpp:273-282]()

### Halide Runtime Types

The code generator looks up and caches LLVM struct types for runtime structures:

| Type Name | Struct Type | Purpose |
|-----------|-------------|---------|
| `halide_buffer_t_type` | `struct.halide_buffer_t` | Buffer descriptor |
| `type_t_type` | `struct.halide_type_t` | Type descriptor |
| `dimension_t_type` | `struct.halide_dimension_t` | Dimension descriptor |
| `metadata_t_type` | `struct.halide_filter_metadata_t` | Filter metadata |
| `argument_t_type` | `struct.halide_filter_argument_t` | Argument metadata |
| `scalar_value_t_type` | `struct.halide_scalar_value_t` | Scalar value union |
| `device_interface_t_type` | `struct.halide_device_interface_t` | Device interface |
| `pseudostack_slot_t_type` | `struct.halide_pseudostack_slot_t` | Pseudostack entry |
| `semaphore_t_type` | `struct.halide_semaphore_t` | Semaphore |

These types are retrieved via `get_llvm_struct_type_by_name()` and stored as member variables.

Sources: [src/CodeGen_LLVM.cpp:419-446]()

### Function Signatures

The `signature_to_type()` method converts Halide function signatures to LLVM function types:

```mermaid
flowchart LR
    ExternSignature["ExternSignature"] --> ret_type["Get Return Type"]
    ret_type --> void_check{Is Void Return?}
    void_check -->|Yes| void_t_return["Return Type = void_t"]
    void_check -->|No| upgrade_ret["Return Type = llvm_type_of(upgrade_type_for_argument_passing(ret_type))"]
    
    ExternSignature --> arg_types["Get Argument Types"]
    arg_types --> for_each["For Each Argument"]
    for_each --> buffer_check{Is Buffer?}
    buffer_check -->|Yes| ptr_arg["Argument Type = ptr_t"]
    buffer_check -->|No| upgrade_arg["Argument Type = llvm_type_of(upgrade_type_for_argument_passing(type))"]
    
    void_t_return --> create_fn_type["llvm::FunctionType::get(ret_type, arg_types, false)"]
    upgrade_ret --> create_fn_type
    ptr_arg --> create_fn_type
    upgrade_arg --> create_fn_type
```

Sources: [src/CodeGen_LLVM.cpp:345-359]()

### Destructor Management

The code generator provides a mechanism to register cleanup functions that run when a function returns:

**Destructor System**
```mermaid
flowchart TD
    register["register_destructor(fn, obj, when)"] --> create_slot["Create Stack Slot for Object"]
    create_slot --> store_obj["Store Object in Slot"]
    store_obj --> get_dtor_block["get_destructor_block()"]
    
    get_dtor_block --> block_exists{Block Exists?}
    block_exists -->|No| create_block["Create Destructor Block"]
    create_block --> phi["Create PHI Node for Error Code"]
    phi --> ret_inst["Create Return Instruction"]
    block_exists -->|Yes| existing_block["Use Existing Block"]
    
    ret_inst --> insert_call["Insert call_destructor()"]
    existing_block --> insert_call
    insert_call --> check_when{DestructorType?}
    check_when -->|Always| should_call_true["should_call = true"]
    check_when -->|OnError| should_call_error["should_call = (error_code != 0)"]
    check_when -->|OnSuccess| should_call_success["should_call = (error_code == 0)"]
```

| DestructorType | When Destructor Runs |
|----------------|---------------------|
| `Always` | Always runs on function exit |
| `OnError` | Runs only if function returns non-zero error code |
| `OnSuccess` | Runs only if function returns zero error code |

Sources: [src/CodeGen_LLVM.cpp:753-827](), [src/CodeGen_LLVM.h:295-298]()

## Code Output Formats

Once LLVM IR has been generated and optimized, it can be output in several formats:

1. **Object Files**: Compiled machine code that can be linked into executables
2. **Assembly**: Human-readable assembly code
3. **LLVM Bitcode**: LLVM's binary representation of IR
4. **JIT Compiled Code**: Directly executable in memory

The output process is handled by the `LLVM_Output` module, which provides functions for each output format.

Sources: [src/LLVM_Output.cpp:1-22](), [src/LLVM_Output.h:31-44]()

## Architecture-Specific Optimizations

### Hexagon Optimizations

The Hexagon DSP (Digital Signal Processor) is particularly important for Halide's mobile and embedded use cases. Halide includes specialized optimizations for Hexagon:

1. **HVX Vector Operations**: Utilizes Hexagon Vector Extensions for SIMD operations
2. **Alignment Optimization**: Ensures memory accesses are properly aligned
3. **Interleave/Deinterleave**: Special handling for Hexagon's interleaved vector operations
4. **Shuffle Optimization**: Optimizes vector shuffle operations for Hexagon

```mermaid
flowchart TD
    HalideIR["Halide IR"] --> HexagonPreprocess["Hexagon-specific Preprocessing"]
    HexagonPreprocess --> UnpredicateLoads["Unpredicate Loads and Stores"]
    UnpredicateLoads --> ScatterGather["Generate Scatter/Gather"]
    ScatterGather --> OptimizeShuffles["Optimize Shuffles"]
    OptimizeShuffles --> AlignLoads["Align Loads"]
    AlignLoads --> LoopCarry["Loop Carry Optimization"]
    LoopCarry --> OptimizeInstructions["Optimize Hexagon Instructions"]
    OptimizeInstructions --> InjectLocks["Inject HVX Locks"]
    InjectLocks --> LLVMGeneration["LLVM IR Generation"]
```

Sources: [src/CodeGen_Hexagon.cpp:475-536](), [src/HexagonOptimize.cpp:485-1116](), [src/HexagonOptimize.h:18-41]()

### X86 Optimizations

For X86 targets, Halide optimizes for various SIMD instruction sets:

1. **SSE/AVX/AVX2/AVX-512**: Utilizes vector instructions for data parallelism
2. **FMA**: Fused multiply-add operations for floating-point computations
3. **Intrinsic Mapping**: Maps Halide operations to LLVM intrinsics for X86
4. **Vector Width**: Automatically selects appropriate vector width based on available instruction sets

Sources: [src/CodeGen_X86.cpp:69-127](), [src/CodeGen_X86.cpp:132-298]()

### ARM Optimizations

ARM-specific optimizations include:

1. **NEON/SVE**: Vector instruction sets for ARM
2. **Fixed vs. Scalable Vectors**: Support for both traditional fixed-length and SVE scalable vectors
3. **Intrinsic Patterns**: Pattern matching for ARM-specific operations

Sources: [src/CodeGen_ARM.cpp:138-238](), [src/CodeGen_ARM.cpp:239-342]()

## JIT Compilation

In addition to ahead-of-time compilation, Halide supports just-in-time (JIT) compilation via LLVM's JIT infrastructure. This is managed by the `JITModule` class.

```mermaid
flowchart TD
    JITCompile["JIT Compilation Request"] --> CompileModule["compile_module_to_llvm_module()"]
    CompileModule --> CreateJIT["Create LLVM JIT Compiler"]
    CreateJIT --> AddModule["Add LLVM Module to JIT"]
    AddModule --> ResolveSymbols["Resolve External Symbols"]
    ResolveSymbols --> CompileFunction["Compile Function"]
    CompileFunction --> GetFunctionPtr["Get Function Pointer"]
    GetFunctionPtr --> ExecuteFunction["Execute Function"]
```

The JIT compilation process:

1. Generate LLVM IR using the standard code generation pipeline
2. Create an LLVM JIT execution engine
3. Add the LLVM module to the JIT engine
4. Compile the code and obtain function pointers
5. Execute the compiled code directly from memory

Sources: [src/JITModule.cpp:180-196](), [src/JITModule.cpp:251-330]()

## Targets and Cross-Compilation

Halide's LLVM backend supports cross-compilation to various targets by configuring the appropriate LLVM target triple and target features. Target-specific settings include:

- CPU architecture and features
- Vector instruction set support
- ABI specifications
- Operating system
- Object format

```mermaid
flowchart TD
    Target["Halide Target"] --> TargetFeatures["Target Features"]
    Target --> LLVM_Triple["LLVM Target Triple"]
    
    TargetFeatures --> |"X86-specific"| AVX["AVX/AVX2/AVX512"]
    TargetFeatures --> |"ARM-specific"| NEON["NEON/SVE"]
    TargetFeatures --> |"Hexagon-specific"| HVX["HVX v60/v62/v65/v66"]
    
    LLVM_Triple --> |"architecture-vendor-os"| TargetMachine["LLVM Target Machine"]
    TargetFeatures --> TargetMachine
    
    TargetMachine --> DataLayout["Data Layout"]
    TargetMachine --> TargetLibraryInfo["Target Library Info"]
    TargetMachine --> CPUFeatures["CPU Features"]
    
    DataLayout --> CodeGen["Code Generation"]
    TargetLibraryInfo --> CodeGen
    CPUFeatures --> CodeGen
```

Sources: [src/CodeGen_LLVM.cpp:121-132](), [src/CodeGen_X86.cpp:31-64](), [src/CodeGen_ARM.cpp:47-69]()

## LLVM Runtime Support

Halide links in a runtime library that provides essential functions for memory management, threading, and other runtime services. The LLVM code generator embeds calls to these runtime functions.

Key runtime components:

1. **Buffer Management**: Functions for allocating and managing buffers
2. **Error Handling**: Facilities for reporting and handling errors
3. **Parallel Execution**: Thread pool and task system
4. **Device Interaction**: Functions for interacting with GPU and other accelerators
5. **Tracing and Debugging**: Support for tracing execution and debugging

Sources: [src/LLVM_Runtime_Linker.h](), [src/CodeGen_LLVM.cpp:729-784]()

## Conclusion

Halide's LLVM code generation system provides a powerful and flexible way to translate high-level Halide programs into efficient machine code for a variety of target architectures. By leveraging LLVM's optimization infrastructure and adding Halide-specific optimizations, Halide can generate high-performance code while maintaining a clean separation between algorithm and schedule.

The architecture-specific code generators allow Halide to take advantage of specialized instruction sets and architectural features while maintaining a unified high-level representation. The combination of ahead-of-time and just-in-time compilation options provides flexibility for different deployment scenarios.

---

# Page: CPU Architecture Backends

# CPU Architecture Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AlignLoads.cpp](src/AlignLoads.cpp)
- [src/AlignLoads.h](src/AlignLoads.h)
- [src/CodeGen_ARM.cpp](src/CodeGen_ARM.cpp)
- [src/CodeGen_Hexagon.cpp](src/CodeGen_Hexagon.cpp)
- [src/CodeGen_Internal.cpp](src/CodeGen_Internal.cpp)
- [src/CodeGen_Internal.h](src/CodeGen_Internal.h)
- [src/CodeGen_LLVM.cpp](src/CodeGen_LLVM.cpp)
- [src/CodeGen_LLVM.h](src/CodeGen_LLVM.h)
- [src/CodeGen_PTX_Dev.cpp](src/CodeGen_PTX_Dev.cpp)
- [src/CodeGen_X86.cpp](src/CodeGen_X86.cpp)
- [src/HexagonAlignment.h](src/HexagonAlignment.h)
- [src/HexagonOptimize.cpp](src/HexagonOptimize.cpp)
- [src/HexagonOptimize.h](src/HexagonOptimize.h)
- [src/runtime/hvx_128.ll](src/runtime/hvx_128.ll)

</details>



## Purpose and Scope

This page documents the architecture-specific CPU code generators that inherit from `CodeGen_LLVM` and emit optimized LLVM IR for x86, ARM, and Hexagon processors. These backends handle SIMD intrinsic selection, architecture-specific pattern matching, and target-specific IR transformations.

For the base LLVM code generation infrastructure, see [LLVM Backend Base](#6.1). For GPU device code generation, see [GPU Device Code Generators](#6.3). For C++ source code generation, see [C++ Backend and WebAssembly](#6.4).

---

## Backend Architecture

### Class Hierarchy

```mermaid
graph TD
    CodeGen_LLVM["CodeGen_LLVM<br/>(Base Class)"]
    CodeGen_Posix["CodeGen_Posix<br/>(POSIX systems)"]
    CodeGen_X86["CodeGen_X86<br/>(x86/x64)"]
    CodeGen_ARM["CodeGen_ARM<br/>(ARM/AArch64)"]
    CodeGen_Hexagon["CodeGen_Hexagon<br/>(Hexagon DSP)"]
    
    CodeGen_LLVM --> CodeGen_Posix
    CodeGen_Posix --> CodeGen_X86
    CodeGen_Posix --> CodeGen_ARM
    CodeGen_Posix --> CodeGen_Hexagon
    
    X86_Intrinsics["x86Intrinsic table<br/>SSE/AVX/AVX512"]
    ARM_Intrinsics["ArmIntrinsic table<br/>NEON/SVE"]
    HVX_Intrinsics["HvxIntrinsic table<br/>HVX operations"]
    
    CodeGen_X86 -.uses.-> X86_Intrinsics
    CodeGen_ARM -.uses.-> ARM_Intrinsics
    CodeGen_Hexagon -.uses.-> HVX_Intrinsics
```

**Sources:** [src/CodeGen_LLVM.cpp:205-223](), [src/CodeGen_X86.cpp:76-116](), [src/CodeGen_ARM.cpp:166-260](), [src/CodeGen_Hexagon.cpp:34-142]()

### Factory Pattern

The appropriate backend is instantiated via `CodeGen_LLVM::new_for_target()`:

```mermaid
graph LR
    Target["Target"]
    Factory["CodeGen_LLVM::new_for_target()"]
    X86["CodeGen_X86"]
    ARM["CodeGen_ARM"]
    Hexagon["CodeGen_Hexagon"]
    
    Target --> Factory
    Factory -->|"arch == X86"| X86
    Factory -->|"arch == ARM"| ARM
    Factory -->|"arch == Hexagon"| Hexagon
```

The factory examines `target.arch` and returns the appropriate subclass instance.

**Sources:** [src/CodeGen_LLVM.cpp:205-223]()

---

## x86 Backend (`CodeGen_X86`)

### Feature Flag Completion

The x86 backend uses `complete_x86_target()` to populate implied feature flags based on the target's declared features. This ensures pattern matching can check for the oldest supporting instruction set without enumerating all newer sets.

```mermaid
graph TD
    AVX512_SPR["AVX512_SapphireRapids"] --> AVX512_Zen4["AVX512_Zen4"]
    AVX512_SPR --> AVXVNNI["AVXVNNI"]
    AVX512_Zen4 --> AVX512_CNL["AVX512_Cannonlake"]
    AVX512_CNL --> AVX512_SKX["AVX512_Skylake"]
    AVX512_SKX --> AVX512["AVX512"]
    AVX512 --> AVX2["AVX2"]
    AVX2 --> AVX["AVX"]
    AVX2 --> F16C["F16C"]
    AVX2 --> FMA["FMA"]
    AVX --> SSE41["SSE41"]
```

**Sources:** [src/CodeGen_X86.cpp:31-73]()

### Intrinsic Table Structure

The x86 backend defines intrinsics in the `x86Intrinsic` struct and `intrinsic_defs[]` table:

| Field | Purpose |
|-------|---------|
| `intrin_name` | LLVM intrinsic name (e.g., `"llvm.x86.sse2.pavg.b"`) |
| `ret_type` | Return type specification |
| `name` | Halide intrinsic name (e.g., `"rounding_halving_add"`) |
| `arg_types[]` | Array of argument types |
| `feature` | Minimum required target feature |
| `flags` | Options like `AccessesMemory` |

**Sources:** [src/CodeGen_X86.cpp:122-134](), [src/CodeGen_X86.cpp:136-303]()

### Pattern Matching Examples

**Saturating Arithmetic:**

```mermaid
graph LR
    Pattern["i8_sat(a + b)"]
    Intrinsic["llvm.sadd.sat.v16i8"]
    Target["SSE (implicit)"]
    
    Pattern --> Intrinsic
    Intrinsic -.requires.-> Target
```

The backend matches `saturating_add` patterns for various widths and translates them to LLVM saturating add intrinsics.

**Horizontal Widening Add:**

```mermaid
graph LR
    Pattern["uint16 += uint8 pairs"]
    Wrapper["hadd_pmadd_u8_sse3"]
    Intrinsic["llvm.x86.ssse3.pmadd.ub.sw"]
    
    Pattern --> Wrapper
    Wrapper --> Intrinsic
```

These use 2-way dot product instructions (`pmadd`) to implement horizontal adds efficiently.

**Sources:** [src/CodeGen_X86.cpp:157-262](), [src/CodeGen_Internal.cpp:1-328]()

### Vector Reduction Patterns

The x86 backend implements `codegen_vector_reduce()` to handle vector reductions using architecture-specific shuffle-and-reduce patterns:

```mermaid
graph TD
    VectorReduce["VectorReduce op"]
    CheckOp["Check operation type"]
    Horizontal["Horizontal reduce<br/>(SSE3 hadd/hsub)"]
    TreeReduce["Tree reduce<br/>(shuffle + op)"]
    
    VectorReduce --> CheckOp
    CheckOp -->|"Add/Sub with SSE3"| Horizontal
    CheckOp -->|"Other ops"| TreeReduce
```

**Sources:** [src/CodeGen_X86.cpp:869-1048]()

---

## ARM Backend (`CodeGen_ARM`)

### Feature Relationships

ARM architecture features have hierarchical relationships:

```mermaid
graph TD
    ARMv89a --> ARMv88a --> ARMv87a --> ARMv86a --> ARMv85a --> ARMv84a
    ARMv84a --> ARMv83a --> ARMv82a --> ARMv81a --> ARMv8a
    
    SVE2["SVE2"] --> ARMFp16["ARMFp16"]
    SVE2 --> ARMDotProd["ARMDotProd"]
    SVE["SVE"] --> ARMFp16
```

The function `complete_arm_target()` ensures that when a higher version is specified, all implied features are set.

**Sources:** [src/CodeGen_ARM.cpp:38-97]()

### Intrinsic Definition Structure

ARM intrinsics use the `ArmIntrinsic` struct with dual naming for 32-bit and 64-bit variants:

| Field | Purpose |
|-------|---------|
| `arm32` | 32-bit NEON intrinsic name |
| `arm64` | 64-bit NEON intrinsic name |
| `ret_type` | Return type |
| `name` | Halide operation name |
| `arg_types[]` | Argument types |
| `flags` | Options (see below) |

**Key flags:**
- `HalfWidth`: Generate full-width version from half-width
- `ScalarsAreVectors`: Scalar args are actually vector parameters
- `SveInactiveArg`: SVE intrinsic needs inactive lane values
- `SveNoPredicate`: SVE intrinsic doesn't take predicate mask
- `RequireFp16`: Requires ARMFp16 feature

**Sources:** [src/CodeGen_ARM.cpp:386-411](), [src/CodeGen_ARM.cpp:413-758]()

### Pattern Matching Categories

**Narrowing with Rounding:**

```mermaid
graph LR
    RADDHN["Pattern:<br/>i8(rounding_shift_right(i16+i16, 8))"]
    Intrin["rounding_add_narrow"]
    NEON["vraddhn/vraddhn2"]
    
    RADDHN --> Intrin
    Intrin --> NEON
```

**Saturating Operations:**

The ARM backend defines extensive saturating narrow, shift, and arithmetic patterns:

```
saturating_narrow: SQXTN, UQXTN, SQXTUN
saturating_shift_left: SQSHL, UQSHL, SQSHLU  
saturating_shift_right_narrow: SQSHRN, SQRSHRUN, UQRSHRN
```

**Sources:** [src/CodeGen_ARM.cpp:267-383]()

### SVE2 Support

For targets with SVE or SVE2, the backend handles scalable vectors:

```mermaid
graph TD
    CheckSVE["Check for SVE/SVE2"]
    Constraint["VectorTypeConstraint"]
    Fixed["Fixed vectors<br/>(NEON)"]
    Scalable["Scalable vectors<br/>(SVE)"]
    
    CheckSVE --> Constraint
    Constraint -->|"NoSVE"| Fixed
    Constraint -->|"AllowSVE"| Scalable
```

The `target_vscale()` method returns the scalable vector factor, and `llvm_type_with_constraint()` creates the appropriate vector type.

**Sources:** [src/CodeGen_ARM.cpp:1231-1243](), [src/CodeGen_ARM.cpp:176-186]()

### Dot Product Patterns

ARM has specialized dot product instructions for machine learning workloads:

```mermaid
graph LR
    Pattern["dot_product(i32, i8x4, i8x4)"]
    Check["codegen_dot_product_vector_reduce"]
    SDOT["sdot/udot instructions"]
    
    Pattern --> Check
    Check -->|"ARMDotProd"| SDOT
```

These are matched in `codegen_dot_product_vector_reduce()` and emit 4-way dot products.

**Sources:** [src/CodeGen_ARM.cpp:1949-2111]()

---

## Hexagon Backend (`CodeGen_Hexagon`)

### HVX Architecture Overview

The Hexagon backend targets Qualcomm's Hexagon Vector eXtensions (HVX), which operate on 64-byte (v62-v65) or 128-byte (v66+) vectors.

```mermaid
graph TD
    Target["Target with HVX feature"]
    ISAVersion["ISA Version Detection"]
    V62["v62: 64-byte vectors"]
    V65["v65: 64-byte vectors<br/>+ scatter/gather"]
    V66["v66: 128-byte vectors"]
    V68["v68: 128-byte vectors<br/>+ enhanced ops"]
    
    Target --> ISAVersion
    ISAVersion -->|"HVX_v62"| V62
    ISAVersion -->|"HVX_v65"| V65
    ISAVersion -->|"HVX_v66"| V66
    ISAVersion -->|"HVX_v68"| V68
```

**Sources:** [src/CodeGen_Hexagon.cpp:129-142]()

### Compilation Pipeline

The Hexagon backend applies a series of specialized passes before standard code generation:

```mermaid
graph TD
    Start["LoweredFunc body"]
    Unpredicate["sloppy_unpredicate_loads_and_stores"]
    ScatterGather["scatter_gather_generator<br/>(v65+)"]
    Shuffles["optimize_hexagon_shuffles"]
    AlignLoads["align_loads"]
    LoopCarry["loop_carry"]
    Optimize["optimize_hexagon_instructions"]
    HVXLocks["inject_hvx_lock_unlock"]
    CodeGen["Standard LLVM codegen"]
    
    Start --> Unpredicate
    Unpredicate --> ScatterGather
    ScatterGather --> Shuffles
    Shuffles --> AlignLoads
    AlignLoads --> LoopCarry
    LoopCarry --> Optimize
    Optimize --> HVXLocks
    HVXLocks --> CodeGen
```

**Sources:** [src/CodeGen_Hexagon.cpp:475-536]()

### Unpredicated Loads and Stores

`SloppyUnpredicateLoadsAndStores` converts vector-predicated dense loads into scalar predicates, exploiting Hexagon's ability to safely read past buffer ends:

```mermaid
graph LR
    Predicated["Load with vector predicate"]
    Check["is_dense_ramp or Broadcast?"]
    Scalar["Convert to scalar predicate<br/>(OR of all lanes)"]
    
    Predicated --> Check
    Check -->|"Yes"| Scalar
```

This enables more efficient instruction selection since HVX lacks native predicated vector loads.

**Sources:** [src/CodeGen_Hexagon.cpp:196-320]()

### Shuffle Optimization

`optimize_hexagon_shuffles()` matches shuffle patterns and replaces them with `vlut` (vector lookup table) operations:

```mermaid
graph TD
    Shuffle["Shuffle operation"]
    Pattern["Pattern matching"]
    Slice["slice_vector"]
    Concat["concat_vectors"]
    Extract["extract_element"]
    Vlut["vlut instruction"]
    
    Shuffle --> Pattern
    Pattern --> Slice
    Pattern --> Concat
    Pattern --> Extract
    Slice --> Vlut
    Concat --> Vlut
    Extract --> Vlut
```

The `vlut` instruction can perform arbitrary byte permutations within 64-byte boundaries.

**Sources:** [src/CodeGen_Hexagon.cpp:497-502](), [src/HexagonOptimize.cpp:1-3199]()

### Load Alignment

The `align_loads()` pass rewrites unaligned loads into aligned loads followed by slicing:

```mermaid
graph TD
    UnalignedLoad["Unaligned load<br/>base+offset"]
    Analyze["HexagonAlignmentAnalyzer"]
    AlignedLoad["Aligned native vector load"]
    Slice["Shuffle::make_slice"]
    
    UnalignedLoad --> Analyze
    Analyze --> AlignedLoad
    AlignedLoad --> Slice
```

For strided loads (stride 2, 3, or 4), it loads a dense vector and slices out the strided elements.

**Sources:** [src/AlignLoads.cpp:15-165](), [src/HexagonAlignment.h:1-70]()

### Loop Carry Optimization

`loop_carry()` forwards vector values across loop iterations when the next iteration needs the previous iteration's results:

```mermaid
graph TD
    Loop["Analyze loop"]
    Detect["Detect carried dependencies"]
    Allocate["Allocate vector registers<br/>(max 16)"]
    Forward["Generate forwarding code"]
    
    Loop --> Detect
    Detect --> Allocate
    Allocate --> Forward
```

This optimization is critical for filters and convolutions where each output uses previous outputs.

**Sources:** [src/CodeGen_Hexagon.cpp:512-517]()

### HVX Locking

Hexagon requires explicit HVX context acquisition. `inject_hvx_lock_unlock()` wraps code that uses vector operations:

```mermaid
graph TD
    Scan["Scan IR for vector ops"]
    Parallel["For parallel loops"]
    Prolog["if uses_hvx:<br/>halide_qurt_hvx_unlock()"]
    Body["Parallel loop body"]
    Acquire["halide_qurt_hvx_lock()<br/>register destructor"]
    Epilog["if uses_hvx:<br/>halide_qurt_hvx_lock()"]
    
    Scan --> Parallel
    Parallel --> Prolog
    Prolog --> Body
    Body --> Acquire
    Body --> Epilog
```

The outer context holds the lock, releases it before parallelizing, and re-acquires after. Each thread acquires its own lock.

**Sources:** [src/CodeGen_Hexagon.cpp:322-473](), [src/CodeGen_Hexagon.cpp:144-182]()

### Intrinsic Structure

Hexagon intrinsics use the `HvxIntrinsic` struct:

| Field | Purpose |
|-------|---------|
| `id` | LLVM intrinsic ID (e.g., `llvm::Intrinsic::hexagon_V6_vzb_128B`) |
| `ret_type` | Return type |
| `name` | Halide operation name |
| `arg_types[]` | Argument types |
| `flags` | `BroadcastScalarsToWords`, `v65OrLater` |

The intrinsic definitions use placeholders like `kOneX = 64 * 8` for native vector width, which are adjusted based on the actual HVX vector size (64 or 128 bytes).

**Sources:** [src/CodeGen_Hexagon.cpp:538-583](), [src/CodeGen_Hexagon.cpp:585-800]()

### Interleave/Deinterleave Operations

Hexagon instructions naturally interleave/deinterleave during widening/narrowing. The backend provides explicit operations:

```mermaid
graph LR
    Wide["Widening ops<br/>(e.g. vzb, vsh)"]
    Deinterleave["Auto deinterleave"]
    Narrow["Narrowing ops<br/>(e.g. pack)"]
    Interleave["Auto interleave"]
    
    Wide --> Deinterleave
    Narrow --> Interleave
```

`native_interleave()` and `native_deinterleave()` generate calls to intrinsics like `halide.hexagon.interleave.vb`.

**Sources:** [src/HexagonOptimize.cpp:33-85](), [src/runtime/hvx_128.ll:10-61]()

---

## Common Backend Methods

All CPU backends implement these virtual methods from `CodeGen_LLVM`:

| Method | Purpose |
|--------|---------|
| `mcpu_target()` | Target CPU for ISA and tuning |
| `mcpu_tune()` | CPU to tune for (may differ from target) |
| `mattrs()` | Additional attributes string |
| `use_soft_float_abi()` | Whether to use soft float ABI |
| `native_vector_bits()` | Natural vector width in bits |
| `target_vscale()` | Scalable vector scale factor (ARM SVE) |

**Sources:** [src/CodeGen_LLVM.h:110-151]()

### Upgrade Type Policies

Backends may override type upgrade behavior:

```mermaid
graph TD
    Type["Input Type"]
    Arithmetic["upgrade_type_for_arithmetic"]
    Storage["upgrade_type_for_storage"]
    Args["upgrade_type_for_argument_passing"]
    
    Type --> Arithmetic
    Type --> Storage
    Type --> Args
```

For example, ARM may upgrade i8/i16 to i32 for arithmetic, while Hexagon operates natively on smaller types.

**Sources:** [src/CodeGen_ARM.cpp:212-214](), [src/CodeGen_PTX_Dev.cpp:96-99]()

---

## Pattern Matching Infrastructure

### IRMatcher Usage

Backends use `IRMatcher` to define patterns with wildcard expressions:

```cpp
Expr wild_i16x_ = Variable::make(Int(16, 0), "*");
Pattern("rounding_shift_right_narrow", 
        i8(rounding_shift_right(wild_i16x_, wild_u16_)))
```

When a pattern matches, the wildcards are bound to the actual sub-expressions, which are then used to construct the intrinsic call.

**Sources:** [src/CodeGen_ARM.cpp:217-383](), [src/HexagonOptimize.cpp:166-343]()

### Pattern Application Flow

```mermaid
graph TD
    Visit["visit(const Cast/Add/etc*)"]
    TryPatterns["Try pattern list"]
    Match["expr_match(pattern, expr)"]
    ProcessFlags["process_match_flags"]
    Transform["Replace with intrinsic call"]
    Default["Default codegen"]
    
    Visit --> TryPatterns
    TryPatterns --> Match
    Match -->|"Success"| ProcessFlags
    ProcessFlags --> Transform
    Match -->|"Fail"| Default
```

**Sources:** [src/HexagonOptimize.cpp:306-343]()

---

# Page: GPU Device Code Generators

# GPU Device Code Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CodeGen_C.cpp](src/CodeGen_C.cpp)
- [src/CodeGen_C.h](src/CodeGen_C.h)
- [src/CodeGen_D3D12Compute_Dev.cpp](src/CodeGen_D3D12Compute_Dev.cpp)
- [src/CodeGen_D3D12Compute_Dev.h](src/CodeGen_D3D12Compute_Dev.h)
- [src/CodeGen_GPU_Dev.cpp](src/CodeGen_GPU_Dev.cpp)
- [src/CodeGen_GPU_Dev.h](src/CodeGen_GPU_Dev.h)
- [src/CodeGen_Metal_Dev.cpp](src/CodeGen_Metal_Dev.cpp)
- [src/CodeGen_Metal_Dev.h](src/CodeGen_Metal_Dev.h)
- [src/CodeGen_OpenCL_Dev.cpp](src/CodeGen_OpenCL_Dev.cpp)
- [src/CodeGen_OpenCL_Dev.h](src/CodeGen_OpenCL_Dev.h)
- [src/CodeGen_PTX_Dev.h](src/CodeGen_PTX_Dev.h)
- [src/CodeGen_Vulkan_Dev.cpp](src/CodeGen_Vulkan_Dev.cpp)
- [src/CodeGen_WebGPU_Dev.cpp](src/CodeGen_WebGPU_Dev.cpp)
- [src/FuseGPUThreadLoops.cpp](src/FuseGPUThreadLoops.cpp)
- [src/IR.cpp](src/IR.cpp)
- [src/IR.h](src/IR.h)
- [src/IROperator.cpp](src/IROperator.cpp)
- [src/IROperator.h](src/IROperator.h)
- [src/IRPrinter.cpp](src/IRPrinter.cpp)
- [src/IRPrinter.h](src/IRPrinter.h)
- [src/runtime/ptx_dev.ll](src/runtime/ptx_dev.ll)
- [test/correctness/metal_precompiled_shaders.cpp](test/correctness/metal_precompiled_shaders.cpp)
- [test/correctness/vector_shuffle.cpp](test/correctness/vector_shuffle.cpp)

</details>



## Purpose and Scope

This page describes the GPU device code generation system in Halide, which translates Halide IR into executable shader code for various GPU APIs. These code generators produce device-side kernel code (shaders) that run on GPU hardware, as distinct from host-side runtime code (covered in [7.3](#7.3)).

The system provides a common interface (`CodeGen_GPU_Dev`) with backend implementations for CUDA (PTX), OpenCL, Metal, Vulkan (SPIR-V), Direct3D 12 Compute (HLSL), and WebGPU (WGSL). For host-side code generation that invokes these kernels, see [6.1](#6.1) and [6.4](#6.4). For GPU runtime implementations, see [7.3](#7.3).

---

## CodeGen_GPU_Dev Interface

The `CodeGen_GPU_Dev` class defines the abstract interface for all GPU device code generators.

### Core Interface Methods

| Method | Purpose |
|--------|---------|
| `add_kernel()` | Compiles a GPU kernel from Halide IR and adds it to the module |
| `init_module()` | (Re)initializes the GPU kernel module |
| `compile_to_src()` | Returns the compiled shader source/binary as a byte vector |
| `get_current_kernel_name()` | Returns the name of the kernel being compiled |
| `api_unique_name()` | Returns the API identifier (e.g., "opencl", "cuda", "metal") |
| `print_gpu_name()` | Transforms variable names according to API naming conventions |
| `kernel_run_takes_types()` | Whether runtime invocation requires type information |

### Backend Implementations

```mermaid
graph TB
    Base["CodeGen_GPU_Dev<br/>(Abstract Interface)"]
    
    Base --> OpenCL["CodeGen_OpenCL_Dev<br/>OpenCL C Kernels"]
    Base --> Metal["CodeGen_Metal_Dev<br/>Metal Shading Language"]
    Base --> PTX["CodeGen_PTX_Dev<br/>PTX/CUDA Assembly"]
    Base --> Vulkan["CodeGen_Vulkan_Dev<br/>SPIR-V Binary"]
    Base --> D3D12["CodeGen_D3D12Compute_Dev<br/>HLSL Shaders"]
    Base --> WebGPU["CodeGen_WebGPU_Dev<br/>WGSL Shaders"]
    
    OpenCL --> OpenCL_C["CodeGen_OpenCL_C<br/>extends CodeGen_GPU_C"]
    Metal --> Metal_C["CodeGen_Metal_C<br/>extends CodeGen_GPU_C"]
    D3D12 --> D3D12_C["CodeGen_D3D12Compute_C<br/>extends CodeGen_GPU_C"]
    WebGPU --> WebGPU_WGSL["CodeGen_WGSL<br/>extends CodeGen_GPU_C"]
    
    PTX --> LLVM_PTX["LLVM PTX Backend<br/>via CodeGen_LLVM"]
    Vulkan --> SPIR_V["SPIR-V IR Builder<br/>Direct Binary Emission"]
```

Sources: [src/CodeGen_GPU_Dev.h:18-72](), [src/CodeGen_OpenCL_Dev.cpp:30-144](), [src/CodeGen_Metal_Dev.cpp:36-151](), [src/CodeGen_D3D12Compute_Dev.cpp:30-149](), [src/CodeGen_WebGPU_Dev.cpp:22-53]()

---

## Device Code Generation Pipeline

GPU kernels undergo several transformations before reaching the device code generator:

```mermaid
graph TD
    IR["Halide IR<br/>(For loops with GPU scheduling)"]
    IR --> Canon["CanonicalizeGPUVars<br/>Normalize thread/block names"]
    Canon --> Fuse["FuseGPUThreadLoops<br/>Merge thread loops"]
    Fuse --> Extract["ExtractSharedAndHeapAllocations<br/>Hoist shared memory"]
    Extract --> Scalar["ScalarizePredicatedLoadStore<br/>Convert predicated ops"]
    
    Scalar --> Device["CodeGen_GPU_Dev::add_kernel()"]
    Device --> Args["Process DeviceArguments"]
    Args --> Codegen["Backend-Specific Code Generation"]
    
    Codegen --> C_Like["C-Like Backends<br/>(OpenCL, Metal, D3D12, WebGPU)"]
    Codegen --> Binary["Binary Backends<br/>(PTX via LLVM, SPIR-V direct)"]
    
    C_Like --> Source["Shader Source Code<br/>(String)"]
    Binary --> Bin["Binary/Assembly<br/>(Bytes)"]
    
    Source --> Module["Module Buffer"]
    Bin --> Module
```

Sources: [src/FuseGPUThreadLoops.cpp:1-20](), [src/CanonicalizeGPUVars.h](), [src/CodeGen_GPU_Dev.cpp:84-117]()

### GPU-Specific Transformations

The `FuseGPUThreadLoops` pass performs critical transformations:

1. **Thread Loop Fusion**: Combines separate GPU thread loops into a unified dimensionality
2. **Shared Memory Extraction**: Hoists allocations from per-thread to per-block scope
3. **Barrier Stage Analysis**: Tracks synchronization points and allocation lifetimes
4. **Memory Coalescing**: Groups allocations with non-overlapping lifetimes

Sources: [src/FuseGPUThreadLoops.cpp:225-310]()

---

## Backend Implementation Details

### OpenCL Device Code Generator

**Factory Function**: `new_CodeGen_OpenCL_Dev()`  
**API Name**: `"opencl"`  
**Output Format**: OpenCL C source code (text)

#### Architecture

The OpenCL backend uses a two-level class structure:
- `CodeGen_OpenCL_Dev`: Module management and kernel accumulation
- `CodeGen_OpenCL_C`: Inherits from `CodeGen_GPU_C`, generates OpenCL C code

#### Key Features

| Feature | Implementation |
|---------|----------------|
| Vector types | Native OpenCL vector syntax (`float4`, `int2`, etc.) |
| Thread indexing | `get_local_id()`, `get_group_id()` intrinsics |
| Barriers | `barrier(CLK_LOCAL_MEM_FENCE \| CLK_GLOBAL_MEM_FENCE)` |
| Half precision | Requires `CLHalf` target feature |
| Double precision | Requires `CLDoubles` target feature |
| Atomics | `atomic_add`, `atomic_cmpxchg` (64-bit requires `CLAtomics64`) |

#### Type Printing

[src/CodeGen_OpenCL_Dev.cpp:150-209]() - OpenCL types: `half`, `float`, `double`, `char`, `short`, `int`, `long` with vector suffixes

#### Thread Intrinsics

```mermaid
graph LR
    ThreadVar["Halide Thread Variable"]
    ThreadVar -->|"__thread_id_x"| GetLocal0["get_local_id(0)"]
    ThreadVar -->|"__thread_id_y"| GetLocal1["get_local_id(1)"]
    ThreadVar -->|"__thread_id_z"| GetLocal2["get_local_id(2)"]
    ThreadVar -->|"__block_id_x"| GetGroup0["get_group_id(0)"]
    ThreadVar -->|"__block_id_y"| GetGroup1["get_group_id(1)"]
    ThreadVar -->|"__block_id_z"| GetGroup2["get_group_id(2)"]
```

Sources: [src/CodeGen_OpenCL_Dev.cpp:222-238]()

#### Predicated Memory Operations

OpenCL does not support predicated loads/stores natively. The base class converts them to scalar operations wrapped in conditionals via `scalarize_predicated_loads_stores()`.

Sources: [src/CodeGen_GPU_Dev.cpp:86-109](), [src/CodeGen_OpenCL_Dev.cpp:512-571]()

---

### Metal Device Code Generator

**Factory Function**: `new_CodeGen_Metal_Dev()`  
**API Name**: `"metal"`  
**Output Format**: Metal Shading Language source or precompiled metallib binary

#### Architecture

Similar to OpenCL, Metal uses:
- `CodeGen_Metal_Dev`: Module and compilation management
- `CodeGen_Metal_C`: MSL code generation inheriting from `CodeGen_GPU_C`

#### Unique Features

| Feature | Implementation |
|---------|----------------|
| Packed vectors | Storage uses `packed_float4`, computation uses `float4` |
| Thread indexing | `tid_in_tgroup`, `tgroup_index` from `threadgroup_position_in_grid` |
| Address spaces | `device`, `threadgroup`, `constant`, `thread` qualifiers |
| Atomics | `atomic_fetch_add_explicit()` with `memory_order_relaxed` |
| Half precision | Native `half` type support |
| Fast math | `fast::rsqrt()` intrinsic |

#### Type System

The Metal backend distinguishes between **storage types** (packed vectors) and **value types** (regular vectors):

[src/CodeGen_Metal_Dev.cpp:157-195]() - `print_type_maybe_storage()` handles this distinction

Sources: [src/CodeGen_Metal_Dev.cpp:36-151]()

---

### PTX/CUDA Device Code Generator

**Factory Function**: `new_CodeGen_PTX_Dev()`  
**API Name**: `"cuda"`  
**Output Format**: PTX assembly text (via LLVM PTX backend)

#### Architecture

Unlike other GPU backends, PTX generation uses LLVM's built-in PTX backend rather than emitting C-like code. This provides:
- Direct LLVM IR to PTX compilation
- Native NVVM intrinsics
- Optimal instruction selection

#### NVVM Intrinsics

The PTX backend uses LLVM intrinsics defined in [src/runtime/ptx_dev.ll:1-50]():

```cpp
// Thread indexing
@llvm.nvvm.read.ptx.sreg.tid.x()
@llvm.nvvm.read.ptx.sreg.ctaid.x()
@llvm.nvvm.read.ptx.sreg.ntid.x()

// Synchronization  
@llvm.nvvm.barrier0()  // or barrier.cta.sync.aligned.all(i32) in LLVM 20.1.6+

// Atomic operations
@llvm.nvvm.atomic.load.add.f32.p0f32(float*, float)
@llvm.nvvm.atomic.load.add.f64.p0f64(double*, double)
```

Sources: [src/CodeGen_PTX_Dev.h:1-24](), [src/runtime/ptx_dev.ll:1-92]()

---

### Vulkan Device Code Generator

**Factory Function**: `new_CodeGen_Vulkan_Dev()`  
**API Name**: `"vulkan"`  
**Output Format**: SPIR-V binary module

#### Architecture

The Vulkan backend is unique in that it **directly emits SPIR-V binary** rather than generating intermediate source code. This is handled by the `SpirvIR` system.

```mermaid
graph TD
    IR["Halide IR"]
    IR --> Visitor["CodeGen_Vulkan_Dev<br/>IRVisitor Pattern"]
    Visitor --> Builder["SpvBuilder<br/>SPIR-V Instruction Builder"]
    Builder --> Module["SpvModule<br/>SPIR-V Module Assembly"]
    Module --> Binary["SPIR-V Binary<br/>(uint32_t sequence)"]
    
    Builder --> Types["SpvBuilder::declare_type()"]
    Builder --> Funcs["SpvBuilder::declare_function()"]
    Builder --> Vars["SpvBuilder::declare_variable()"]
    Builder --> Insts["SpvBuilder::append()"]
```

#### SPIR-V Generation Process

1. **Type Declaration**: All used types are declared upfront with `declare_type()`
2. **Variable Declaration**: Buffers, uniforms, shared memory declared with storage classes
3. **Entry Point Setup**: Kernel parameters bound to descriptor sets
4. **Instruction Emission**: IR traversal emits SPIR-V instructions directly
5. **Module Finalization**: SPIR-V binary assembled and validated

Sources: [src/CodeGen_Vulkan_Dev.cpp:1-50](), [src/SpirvIR.h]()

#### Storage Classes and Bindings

Vulkan requires explicit storage class and descriptor set bindings:

| Halide Concept | SPIR-V Storage Class | Binding |
|----------------|---------------------|---------|
| Device buffers | `StorageClassStorageBuffer` | Descriptor set 0 |
| Shared memory | `StorageClassWorkgroup` | N/A |
| Constants | `StorageClassUniformConstant` | Descriptor set 0 |
| Thread variables | `StorageClassFunction` | N/A |

Sources: [src/CodeGen_Vulkan_Dev.cpp]()

---

### D3D12 Compute Device Code Generator

**Factory Function**: `new_CodeGen_D3D12Compute_Dev()`  
**API Name**: `"d3d12compute"`  
**Output Format**: HLSL shader source (Shader Model 5.1)

#### Architecture

D3D12 Compute uses HLSL (High-Level Shading Language):
- `CodeGen_D3D12Compute_Dev`: Module management
- `CodeGen_D3D12Compute_C`: HLSL code generation

#### Key HLSL Characteristics

| Feature | HLSL Implementation |
|---------|---------------------|
| Entry point | `[numthreads(X,Y,Z)] void kernel_name(...)` |
| Thread ID | `SV_GroupThreadID`, `SV_GroupID` semantics |
| Barriers | `GroupMemoryBarrierWithGroupSync()` |
| Atomics | `InterlockedAdd()`, `InterlockedCompareExchange()` |
| Integer suffixes | `123u` style (different from C's `123UL`) |
| Storage | RWStructuredBuffer for device memory |

#### Type System Constraints

HLSL SM 5.1 has limitations:
- No 64-bit integers
- Limited support for 64-bit floats
- Requires special handling for doubles (pack/unpack as `uint` pairs)

[src/CodeGen_D3D12Compute_Dev.cpp:155-246]() - Type printing with HLSL constraints

#### Thread Intrinsics

```mermaid
graph LR
    Halide["Halide Thread Variable"]
    Halide -->|"__thread_id_x"| TID_X["tid_in_tgroup.x"]
    Halide -->|"__thread_id_y"| TID_Y["tid_in_tgroup.y"]
    Halide -->|"__thread_id_z"| TID_Z["tid_in_tgroup.z"]
    Halide -->|"__block_id_x"| BID_X["tgroup_index.x"]
    Halide -->|"__block_id_y"| BID_Y["tgroup_index.y"]
    Halide -->|"__block_id_z"| BID_Z["tgroup_index.z"]
    
    TID_X --> Semantic["uint3 tid_in_tgroup : SV_GroupThreadID"]
    BID_X --> Semantic2["uint3 tgroup_index : SV_GroupID"]
```

Sources: [src/CodeGen_D3D12Compute_Dev.cpp:256-274]()

---

### WebGPU Device Code Generator

**Factory Function**: `new_CodeGen_WebGPU_Dev()`  
**API Name**: `"webgpu"`  
**Output Format**: WGSL (WebGPU Shading Language) source code

#### Architecture

WebGPU uses WGSL, a new shading language designed for the web:
- `CodeGen_WebGPU_Dev`: Module management
- `CodeGen_WGSL`: WGSL code generation

#### WGSL-Specific Features

| Feature | WGSL Syntax |
|---------|-------------|
| Entry point | `@compute @workgroup_size(X,Y,Z) fn kernel_name(...)` |
| Thread ID | `@builtin(local_invocation_id)`, `@builtin(workgroup_id)` |
| Buffer binding | `@group(0) @binding(N) var<storage, read_write>` |
| Barriers | `workgroupBarrier()` |
| Types | `f32`, `i32`, `u32`, `vec2<f32>`, etc. |

#### Type Representation

WGSL uses a clean type system:

[src/CodeGen_WebGPU_Dev.cpp]() - Types: `bool`, `f16`, `f32`, `i32`, `u32`, with `vecN<T>` for vectors

Sources: [src/CodeGen_WebGPU_Dev.cpp:1-60]()

---

## CodeGen_GPU_C Base Class

Most GPU backends (except PTX and Vulkan) inherit from `CodeGen_GPU_C`, which itself inherits from `CodeGen_C`. This provides common functionality for C-like shader languages.

### Common IR Visitor Pattern

```mermaid
graph TD
    IR["Halide IR Node"]
    IR --> Visit["CodeGen_GPU_C::visit(node)"]
    Visit --> Override{"Backend-specific<br/>override?"}
    
    Override -->|Yes| Custom["Backend-specific handling<br/>(e.g., Metal atomics)"]
    Override -->|No| Base["CodeGen_C::visit(node)<br/>(Base implementation)"]
    
    Custom --> Emit["Emit shader code"]
    Base --> Emit
    
    Emit --> Stream["std::ostringstream<br/>Accumulate source"]
```

### Common Overrides

All GPU backends override these key visitor methods:

| IR Node | Purpose |
|---------|---------|
| `visit(const For*)` | Convert GPU loops to thread/block indexing |
| `visit(const Load*)` | Handle vectorized/predicated loads |
| `visit(const Store*)` | Handle vectorized/predicated stores |
| `visit(const Call*)` | Map intrinsics to GPU-specific functions |
| `visit(const Allocate*)` | Emit shared/local memory declarations |
| `visit(const Ramp*)` | Generate vector construction |
| `visit(const Shuffle*)` | Handle vector shuffle operations |

Sources: [src/CodeGen_C.h:1-200](), [src/CodeGen_GPU_Dev.h:72-99]()

### Type Printing Variations

Each backend implements `print_type()` differently:

```cpp
// OpenCL: float4, int2, uchar16
string CodeGen_OpenCL_C::print_type(Type type)

// Metal: float4, packed_float4 (storage)
string CodeGen_Metal_C::print_type(Type type)

// HLSL: float4, uint2, int3 (no u prefix for scalars)
string CodeGen_D3D12Compute_C::print_type(Type type)

// WGSL: vec4<f32>, vec2<u32>
string CodeGen_WGSL::print_type(Type type)
```

Sources: [src/CodeGen_OpenCL_Dev.cpp:150-209](), [src/CodeGen_Metal_Dev.cpp:157-195](), [src/CodeGen_D3D12Compute_Dev.cpp:155-246](), [src/CodeGen_WebGPU_Dev.cpp]()

---

## Device Argument Handling

GPU kernels receive arguments through the `DeviceArgument` structure, which describes each parameter's type, memory requirements, and access pattern.

### DeviceArgument Structure

```mermaid
graph TD
    DevArg["DeviceArgument"]
    DevArg --> Name["name: string"]
    DevArg --> IsBuffer["is_buffer: bool"]
    DevArg --> Type["type: Type"]
    DevArg --> Size["size: Expr"]
    DevArg --> ReadWrite["read/write flags"]
    
    IsBuffer -->|true| Buffer["Buffer Parameter<br/>(device memory pointer)"]
    IsBuffer -->|false| Scalar["Scalar Parameter<br/>(constant value)"]
    
    Buffer --> MemType["memory_type: MemoryType"]
    MemType --> Auto["Auto"]
    MemType --> GPUShared["GPUShared"]
    MemType --> GPUTexture["GPUTexture"]
    MemType --> Heap["Heap"]
```

### Parameter Declaration Patterns

Different backends declare parameters differently:

**OpenCL**:
```c
__kernel void f(__global float* buffer, 
                __local int* shared,
                const int scalar)
```

**Metal**:
```cpp
kernel void f(device float* buffer [[buffer(0)]],
              threadgroup int* shared [[threadgroup(0)]],
              constant int& scalar [[buffer(1)]])
```

**HLSL (D3D12)**:
```hlsl
RWStructuredBuffer<float> buffer : register(u0);
groupshared int shared[SIZE];
cbuffer constants : register(b0) { int scalar; }
```

**WGSL (WebGPU)**:
```wgsl
@group(0) @binding(0) var<storage, read_write> buffer: array<f32>;
var<workgroup> shared: array<i32, SIZE>;
```

Sources: [src/DeviceArgument.h](), [src/CodeGen_OpenCL_Dev.cpp:764-893](), [src/CodeGen_Metal_Dev.cpp:421-555](), [src/CodeGen_D3D12Compute_Dev.cpp:700-850]()

---

## Intrinsic Function Mapping

Each backend maps Halide intrinsics to platform-specific functions.

### Transcendental Functions

```mermaid
graph LR
    Halide["Halide Intrinsic"]
    Halide -->|sqrt_f32| OpenCL["OpenCL: sqrt()"]
    Halide -->|sqrt_f32| Metal["Metal: sqrt()"]
    Halide -->|sqrt_f32| HLSL["HLSL: sqrt()"]
    Halide -->|sqrt_f32| WGSL["WGSL: sqrt()"]
    
    Halide2["fast_inverse_sqrt"]
    Halide2 --> OpenCL2["OpenCL: native_rsqrt()"]
    Halide2 --> Metal2["Metal: fast::rsqrt()"]
    Halide2 --> HLSL2["HLSL: rsqrt()"]
```

### Common Mappings

| Halide | OpenCL | Metal | HLSL | WGSL |
|--------|--------|-------|------|------|
| `abs` | `fabs` | `fabs` | `abs` | `abs` |
| `round` | `rint` | `rint` | `round` | `round` |
| `is_nan` | `isnan` | `isnan` | `isnan` | `isnan` |
| `bool_to_mask` | sign-extend | sign-extend | sign-extend | bitcast |

Sources: [src/CodeGen_OpenCL_Dev.cpp:67-99](), [src/CodeGen_Metal_Dev.cpp:76-105](), [src/CodeGen_D3D12Compute_Dev.cpp:71-103]()

### GPU-Specific Intrinsics

#### gpu_thread_barrier

```mermaid
graph TD
    Call["Call::gpu_thread_barrier(fence_type)"]
    Call --> Fence{"Fence Type"}
    
    Fence -->|Device| OpenCL_Dev["OpenCL: CLK_GLOBAL_MEM_FENCE"]
    Fence -->|Shared| OpenCL_Shared["OpenCL: CLK_LOCAL_MEM_FENCE"]
    
    Fence -->|Device| Metal_Dev["Metal: mem_flags::mem_device"]
    Fence -->|Shared| Metal_Shared["Metal: mem_flags::mem_threadgroup"]
    
    Fence -->|All| HLSL_All["HLSL: GroupMemoryBarrierWithGroupSync()"]
    Fence -->|All| WGSL_All["WGSL: workgroupBarrier()"]
```

Sources: [src/CodeGen_OpenCL_Dev.cpp:342-357](), [src/CodeGen_Metal_Dev.cpp:550-580](), [src/CodeGen_D3D12Compute_Dev.cpp:850-900]()

---

## Atomic Operations

GPU backends support atomic operations with varying capabilities:

### Atomic Support Matrix

| Operation | OpenCL | Metal | HLSL | Vulkan | PTX |
|-----------|--------|-------|------|--------|-----|
| Add (32-bit int) | ✓ | ✓ | ✓ | ✓ | ✓ |
| Add (32-bit float) | ✓ | ✓ | ✓ | ✓ | ✓ |
| Add (64-bit int) | ✓* | ✓ | ✗ | ✓ | ✓ |
| Add (64-bit float) | ✓* | ✓ | ✗ | ✓ | ✓ |
| Compare-and-swap | ✓ | ✓ | ✓ | ✓ | ✓ |

*Requires feature flag (e.g., `CLAtomics64` for OpenCL)

### Implementation Patterns

**Atomic Add (native support)**:
```c
// OpenCL
atomic_add(&buffer[i], value)

// Metal
atomic_fetch_add_explicit(&buffer[i], value, memory_order_relaxed)
```

**Atomic Add (via CAS loop)**:
```c
// For backends without native float atomics
do {
    old_val = buffer[i];
    new_val = old_val + value;
} while(atomic_cmpxchg(&buffer[i], old_val, new_val) != old_val);
```

Sources: [src/CodeGen_OpenCL_Dev.cpp:573-683](), [src/CodeGen_Metal_Dev.cpp:680-760]()

---

## Shared Memory Management

GPU backends extract shared memory allocations from kernels and emit appropriate declarations.

### Shared Memory Extraction Process

```mermaid
graph TD
    IR["Kernel IR with Allocate nodes"]
    IR --> Extract["FuseGPUThreadLoops<br/>ExtractSharedAndHeapAllocations"]
    Extract --> Analyze["Analyze allocation lifetimes<br/>Track barrier stages"]
    Analyze --> Coalesce["Coalesce non-overlapping allocations<br/>Reduce shared memory usage"]
    Coalesce --> Hoist["Hoist to kernel scope"]
    
    Hoist --> OpenCL_Emit["OpenCL: __local T array[SIZE]"]
    Hoist --> Metal_Emit["Metal: threadgroup T array[SIZE]"]
    Hoist --> HLSL_Emit["HLSL: groupshared T array[SIZE]"]
    Hoist --> WGSL_Emit["WGSL: var<workgroup> array<T, SIZE>"]
```

### Lifetime Analysis

The extraction pass tracks when allocations are used relative to synchronization barriers:

[src/FuseGPUThreadLoops.cpp:225-315]() - `SharedAllocation` structure with `liveness` intervals

Sources: [src/FuseGPUThreadLoops.cpp:225-520]()

---

## Vector Code Generation

GPU backends handle vector operations differently:

### Vector Load/Store Patterns

**Aligned Vector Load**:
```c
// OpenCL (using vload)
float4 vec = vload4(0, buffer + index);

// Or native aligned access
float4 vec = ((float4*)buffer)[index];
```

**Unaligned/Scattered Vector Load**:
```c
// Scalarized access
float4 vec;
vec.s0 = buffer[index0];
vec.s1 = buffer[index1];
vec.s2 = buffer[index2];
vec.s3 = buffer[index3];
```

Sources: [src/CodeGen_OpenCL_Dev.cpp:511-571](), [src/CodeGen_Metal_Dev.cpp:420-500]()

### Shuffle Operations

GPU backends handle shuffle operations with varying support:

```mermaid
graph TD
    Shuffle["Shuffle IR Node"]
    Shuffle --> OCL{"Backend"}
    
    OCL -->|OpenCL| Swizzle["Vector swizzle syntax<br/>vec.s0123"]
    OCL -->|Metal| MetalSwizzle["Vector swizzle syntax<br/>vec.xyzw"]
    OCL -->|HLSL| HLSLSwizzle["Vector swizzle syntax<br/>vec.xyzw"]
    OCL -->|WGSL| WGSLVec["vec4<T>(vec[0], vec[1], ...)"]
    
    OCL -->|Vulkan| SPIRV["SPIR-V OpVectorShuffle"]
```

Sources: [src/CodeGen_OpenCL_Dev.cpp:900-1050](), [test/correctness/vector_shuffle.cpp:1-50]()

---

## Memory Type Semantics

Different memory types map to different storage classes/address spaces:

### Memory Type Mapping

| MemoryType | OpenCL | Metal | HLSL | Vulkan SPIR-V |
|------------|--------|-------|------|---------------|
| Auto | `__global` | `device` | RWStructuredBuffer | StorageBuffer |
| GPUShared | `__local` | `threadgroup` | `groupshared` | Workgroup |
| Heap | `__global` | `device` | RWStructuredBuffer | StorageBuffer |
| GPUTexture | `image2d_t` | `texture2d` | Texture2D | Image |

### Constant Memory

Buffers never written to and accessed uniformly can be placed in constant memory:

[src/CodeGen_GPU_Dev.cpp:77-82]() - `is_buffer_constant()` analysis

Sources: [src/CodeGen_GPU_Dev.cpp:16-82](), [src/CodeGen_OpenCL_Dev.cpp:286-292](), [src/CodeGen_Metal_Dev.cpp:220-250]()

---

## Backend Selection and Instantiation

GPU backends are instantiated through factory functions that return `std::unique_ptr<CodeGen_GPU_Dev>`:

```mermaid
graph TD
    Target["Target with GPU feature"]
    Target --> Check{"Which GPU API?"}
    
    Check -->|has_feature(CUDA)| PTX["new_CodeGen_PTX_Dev(target)"]
    Check -->|has_feature(OpenCL)| OpenCL["new_CodeGen_OpenCL_Dev(target)"]
    Check -->|has_feature(Metal)| Metal["new_CodeGen_Metal_Dev(target)"]
    Check -->|has_feature(Vulkan)| Vulkan["new_CodeGen_Vulkan_Dev(target)"]
    Check -->|has_feature(D3D12Compute)| D3D12["new_CodeGen_D3D12Compute_Dev(target)"]
    Check -->|has_feature(WebGPU)| WebGPU["new_CodeGen_WebGPU_Dev(target)"]
    
    PTX --> Device["CodeGen_GPU_Dev*"]
    OpenCL --> Device
    Metal --> Device
    Vulkan --> Device
    D3D12 --> Device
    WebGPU --> Device
```

Sources: [src/CodeGen_PTX_Dev.h:18](), [src/CodeGen_OpenCL_Dev.h:18](), [src/CodeGen_Metal_Dev.h:31](), [src/CodeGen_D3D12Compute_Dev.h:18](), [src/CodeGen_Vulkan_Dev.cpp](), [src/CodeGen_WebGPU_Dev.cpp]()

---

# Page: C++ Backend and WebAssembly

# C++ Backend and WebAssembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [apps/CMakeLists.txt](apps/CMakeLists.txt)
- [apps/cuda_mat_mul/CMakeLists.txt](apps/cuda_mat_mul/CMakeLists.txt)
- [apps/hannk/cmake/superbuild/CMakeLists.txt](apps/hannk/cmake/superbuild/CMakeLists.txt)
- [cmake/BundleStatic.cmake](cmake/BundleStatic.cmake)
- [cmake/FindNodeJS.cmake](cmake/FindNodeJS.cmake)
- [cmake/FindV8.cmake](cmake/FindV8.cmake)
- [cmake/HalideGeneratorHelpers.cmake](cmake/HalideGeneratorHelpers.cmake)
- [cmake/HalideTargetHelpers.cmake](cmake/HalideTargetHelpers.cmake)
- [packaging/CMakeLists.txt](packaging/CMakeLists.txt)
- [src/CodeGen_C.cpp](src/CodeGen_C.cpp)
- [src/CodeGen_C.h](src/CodeGen_C.h)
- [src/CodeGen_D3D12Compute_Dev.cpp](src/CodeGen_D3D12Compute_Dev.cpp)
- [src/CodeGen_D3D12Compute_Dev.h](src/CodeGen_D3D12Compute_Dev.h)
- [src/CodeGen_GPU_Dev.cpp](src/CodeGen_GPU_Dev.cpp)
- [src/CodeGen_GPU_Dev.h](src/CodeGen_GPU_Dev.h)
- [src/CodeGen_Metal_Dev.cpp](src/CodeGen_Metal_Dev.cpp)
- [src/CodeGen_Metal_Dev.h](src/CodeGen_Metal_Dev.h)
- [src/CodeGen_OpenCL_Dev.cpp](src/CodeGen_OpenCL_Dev.cpp)
- [src/CodeGen_OpenCL_Dev.h](src/CodeGen_OpenCL_Dev.h)
- [src/CodeGen_PTX_Dev.h](src/CodeGen_PTX_Dev.h)
- [src/CodeGen_Vulkan_Dev.cpp](src/CodeGen_Vulkan_Dev.cpp)
- [src/CodeGen_WebAssembly.cpp](src/CodeGen_WebAssembly.cpp)
- [src/CodeGen_WebGPU_Dev.cpp](src/CodeGen_WebGPU_Dev.cpp)
- [src/FuseGPUThreadLoops.cpp](src/FuseGPUThreadLoops.cpp)
- [src/IR.cpp](src/IR.cpp)
- [src/IR.h](src/IR.h)
- [src/IROperator.cpp](src/IROperator.cpp)
- [src/IROperator.h](src/IROperator.h)
- [src/IRPrinter.cpp](src/IRPrinter.cpp)
- [src/IRPrinter.h](src/IRPrinter.h)
- [src/WasmExecutor.cpp](src/WasmExecutor.cpp)
- [src/autoschedulers/CMakeLists.txt](src/autoschedulers/CMakeLists.txt)
- [src/runtime/CMakeLists.txt](src/runtime/CMakeLists.txt)
- [src/runtime/ptx_dev.ll](src/runtime/ptx_dev.ll)
- [src/runtime/wasm_math.ll](src/runtime/wasm_math.ll)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/correctness/metal_precompiled_shaders.cpp](test/correctness/metal_precompiled_shaders.cpp)
- [test/correctness/vector_shuffle.cpp](test/correctness/vector_shuffle.cpp)
- [test/generator/CMakeLists.txt](test/generator/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tutorial/CMakeLists.txt](tutorial/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes Halide's C++ code generation backend (`CodeGen_C`) and WebAssembly compilation support (`CodeGen_WebAssembly`). The C++ backend translates Halide IR into portable C++ source code that can be compiled with any standards-compliant C++ compiler. The WebAssembly backend generates code for WebAssembly targets, enabling both AOT and JIT execution of Halide pipelines in WebAssembly environments.

For information about LLVM-based CPU backends (x86, ARM, etc.), see [CPU Architecture Backends](#6.2). For GPU shader generation (OpenCL, Metal, CUDA), see [GPU Device Code Generators](#6.3). For JIT compilation and module execution, see [JIT Compilation System](#8.1).

---

## C++ Backend Architecture

### CodeGen_C Class Hierarchy

The C++ backend is built around the `CodeGen_C` class, which extends `IRPrinter` to emit C++ code from Halide IR. Several specialized subclasses handle GPU host code and device-specific shader generation.

```mermaid
graph TB
    IRPrinter["IRPrinter<br/>(src/IRPrinter.h)"]
    CodeGen_C["CodeGen_C<br/>(src/CodeGen_C.cpp)"]
    CodeGen_GPU_C["CodeGen_GPU_C<br/>(src/CodeGen_C.cpp)"]
    CodeGen_OpenCL_C["CodeGen_OpenCL_Dev::CodeGen_OpenCL_C"]
    CodeGen_Metal_C["CodeGen_Metal_Dev::CodeGen_Metal_C"]
    CodeGen_D3D12_C["CodeGen_D3D12Compute_Dev::CodeGen_D3D12Compute_C"]
    
    IRPrinter --> CodeGen_C
    CodeGen_C --> CodeGen_GPU_C
    CodeGen_GPU_C --> CodeGen_OpenCL_C
    CodeGen_GPU_C --> CodeGen_Metal_C
    CodeGen_GPU_C --> CodeGen_D3D12_C
    
    style CodeGen_C fill:#f9f9f9
    style CodeGen_GPU_C fill:#f9f9f9
```

**Sources:** [src/CodeGen_C.h:1-164](), [src/CodeGen_C.cpp:1-50](), [src/CodeGen_OpenCL_Dev.cpp:59-144](), [src/CodeGen_Metal_Dev.cpp:69-145]()

### Output Kinds

`CodeGen_C` supports multiple output modes controlled by the `OutputKind` enum:

| OutputKind | Purpose | C Linkage | Content |
|-----------|---------|-----------|---------|
| `CHeader` | C header file | Yes | Function declarations only |
| `CPlusPlusHeader` | C++ header file | No | Function declarations only |
| `CImplementation` | C source file | Yes | Function definitions |
| `CPlusPlusImplementation` | C++ source file | No | Function definitions |
| `CExternDecl` | Extern declarations | Yes | Minimal forward declarations |
| `CPlusPlusExternDecl` | C++ extern declarations | No | Minimal forward declarations |
| `CPlusPlusFunctionInfoHeader` | Compile-time metadata | No | `constexpr` argument information |

**Sources:** [src/CodeGen_C.h:31-39](), [src/CodeGen_C.cpp:190-263]()

### Name Mangling Control

The backend controls C vs C++ name mangling through the `set_name_mangling_mode()` method, which wraps code in `extern "C"` blocks when appropriate:

```mermaid
stateDiagram-v2
    [*] --> NameMangling::Default
    NameMangling::Default --> NameMangling::C: set_name_mangling_mode(C)
    NameMangling::C --> NameMangling::Default: set_name_mangling_mode(Default)
    NameMangling::C --> NameMangling::CPlusPlus: set_name_mangling_mode(CPlusPlus)
    NameMangling::CPlusPlus --> NameMangling::C: set_name_mangling_mode(C)
    
    NameMangling::C: emit extern "C" block
    NameMangling::CPlusPlus: no extern "C" wrapper
```

**Sources:** [src/CodeGen_C.cpp:355-373]()

---

## Vector Type Generation

### Vector Typedef System

C++ does not have native vector types, so `CodeGen_C` generates typedefs using one of two implementations selected at compile-time:

```mermaid
graph LR
    TypeInfoGatherer["TypeInfoGatherer<br/>visitor"]
    VectorTypes["std::set&lt;Type&gt;<br/>vector_types_used"]
    NativeVector["NativeVector&lt;T,N&gt;<br/>compiler intrinsics"]
    CppVector["CppVector&lt;T,N&gt;<br/>portable struct"]
    Typedef["typedef declaration<br/>e.g. int32x4"]
    
    TypeInfoGatherer -->|"collects"| VectorTypes
    VectorTypes -->|"halide_cpp_use_native_vector?"| NativeVector
    VectorTypes -->|"fallback"| CppVector
    NativeVector --> Typedef
    CppVector --> Typedef
    
    style TypeInfoGatherer fill:#f9f9f9
    style NativeVector fill:#f9f9f9
    style CppVector fill:#f9f9f9
```

The `TypeInfoGatherer` visitor traverses the IR to find all vector types used, including:
- Vector types from operations (Add, Mul, etc.)
- Shuffle indices (always `int32xN`)
- Widened types from lerp operations
- Broadcast and Ramp node types

**Sources:** [src/CodeGen_C.cpp:93-186](), [src/CodeGen_C.cpp:325-353]()

### Vector Declarations

Vector typedefs are emitted using the `halide_c_template_CodeGen_C_vectors` template, which provides both implementations:

```mermaid
graph TB
    VectorDecl["add_vector_typedefs()"]
    Template["halide_c_template_CodeGen_C_vectors"]
    Macro["#if halide_cpp_use_native_vector()"]
    
    VectorDecl --> Template
    Template --> Macro
    Macro -->|"true"| Native["using int32x4 = NativeVector&lt;int32,4&gt;"]
    Macro -->|"false"| Cpp["using int32x4 = CppVector&lt;int32,4&gt;"]
    
    Native --> Ops1["using int32x4_ops = NativeVectorOps&lt;&gt;"]
    Cpp --> Ops2["using int32x4_ops = CppVectorOps&lt;&gt;"]
    
    style VectorDecl fill:#f9f9f9
```

**Sources:** [src/CodeGen_C.cpp:325-353](), [src/CodeGen_C.cpp:38-39]()

---

## Metadata and Wrapper Generation

### Metadata Functions

For each generated function, `CodeGen_C` emits three metadata-related functions:

```mermaid
graph TB
    MainFunc["int my_function(args...)"]
    ArgvWrapper["int my_function_argv(void **args)"]
    Metadata["const halide_filter_metadata_t*<br/>my_function_metadata()"]
    ConstexprInfo["constexpr std::array&lt;ArgumentInfo&gt;<br/>my_function_argument_info()"]
    
    MainFunc --> ArgvWrapper
    MainFunc --> Metadata
    MainFunc --> ConstexprInfo
    
    ArgvWrapper -->|"calls"| MainFunc
    Metadata -->|"describes"| MainFunc
    ConstexprInfo -->|"compile-time info"| MainFunc
    
    style MainFunc fill:#f9f9f9
```

**Sources:** [src/CodeGen_C.cpp:592-622](), [src/CodeGen_C.cpp:624-830](), [src/CodeGen_C.cpp:832-886]()

### Argument Metadata Structure

The metadata system encodes argument information at runtime and compile-time:

| Function | Purpose | When Available |
|----------|---------|----------------|
| `_argv()` | Accepts arguments as `void**` array | AOT/JIT |
| `_metadata()` | Returns runtime metadata structure | AOT/JIT |
| `_argument_info()` | Returns `constexpr` array of `ArgumentInfo` | Header only |

The `_argument_info()` function is unique because it provides compile-time access to argument information, enabling template metaprogramming:

**Sources:** [src/CodeGen_C.cpp:60-91](), [src/CodeGen_C.cpp:832-886]()

---

## GPU Host Code Generation

### CodeGen_GPU_C Base Class

`CodeGen_GPU_C` extends `CodeGen_C` to handle GPU kernel host code generation. It manages:
- Shared/local memory allocations
- Thread/block dimension tracking
- GPU-specific intrinsics and barriers
- Device API abstractions

```mermaid
graph TB
    CodeGen_GPU_C["CodeGen_GPU_C<br/>(abstract base)"]
    
    OpenCL["CodeGen_OpenCL_Dev::<br/>CodeGen_OpenCL_C"]
    Metal["CodeGen_Metal_Dev::<br/>CodeGen_Metal_C"]
    D3D12["CodeGen_D3D12Compute_Dev::<br/>CodeGen_D3D12Compute_C"]
    WGSL["CodeGen_WebGPU_Dev::<br/>CodeGen_WGSL"]
    
    CodeGen_GPU_C --> OpenCL
    CodeGen_GPU_C --> Metal
    CodeGen_GPU_C --> D3D12
    CodeGen_GPU_C --> WGSL
    
    OpenCL -->|"generates"| OpenCLC["OpenCL C kernels"]
    Metal -->|"generates"| MSL["Metal Shading Language"]
    D3D12 -->|"generates"| HLSL["HLSL Compute Shaders"]
    WGSL -->|"generates"| WGSLCode["WGSL Shaders"]
    
    style CodeGen_GPU_C fill:#f9f9f9
```

**Sources:** [src/CodeGen_C.cpp:943-1022](), [src/CodeGen_OpenCL_Dev.cpp:59-144](), [src/CodeGen_Metal_Dev.cpp:69-145](), [src/CodeGen_D3D12Compute_Dev.cpp:65-144]()

### GPU Kernel Structure

GPU backends generate kernel functions with the following structure:

```mermaid
sequenceDiagram
    participant Host as Host Code
    participant Kernel as GPU Kernel
    participant Shared as Shared Memory
    participant Global as Global Memory
    
    Host->>Kernel: Launch with block/thread dims
    Note over Kernel: Thread ID calculations
    Kernel->>Shared: Allocate shared buffers
    loop Thread Work
        Kernel->>Global: Load from global memory
        Kernel->>Shared: Store to shared memory
        Note over Kernel: Barrier synchronization
        Kernel->>Shared: Load from shared memory
        Kernel->>Global: Store to global memory
    end
```

**Sources:** [src/CodeGen_OpenCL_Dev.cpp:241-257](), [src/CodeGen_Metal_Dev.cpp:149-188]()

---

## WebAssembly Backend

### CodeGen_WebAssembly Architecture

The WebAssembly backend generates LLVM IR targeting the WebAssembly architecture. It extends `CodeGen_Posix` rather than `CodeGen_C`:

```mermaid
graph TB
    CodeGen_Posix["CodeGen_Posix<br/>(LLVM-based)"]
    CodeGen_WebAssembly["CodeGen_WebAssembly<br/>(src/CodeGen_WebAssembly.cpp)"]
    LLVM["LLVM WebAssembly Backend"]
    WasmBinary[".wasm Binary Module"]
    
    CodeGen_Posix --> CodeGen_WebAssembly
    CodeGen_WebAssembly -->|"LLVM IR"| LLVM
    LLVM --> WasmBinary
    
    WasmBinary --> WABT["WABT Interpreter<br/>(wabt::interp)"]
    WasmBinary --> V8["V8 Engine<br/>(v8::Isolate)"]
    
    style CodeGen_WebAssembly fill:#f9f9f9
```

**Sources:** [src/CodeGen_WebAssembly.cpp:1-300]()

### WebAssembly-Specific Lowering

The WebAssembly backend performs several target-specific transformations:

| Transformation | Purpose | Implementation |
|---------------|---------|----------------|
| SIMD intrinsics | Lower to wasm SIMD ops | Pattern matching on IR nodes |
| Integer div/mod | Use euclidean division | Custom lowering (wasm has trapping) |
| Memory operations | 32-bit address space | Pointer truncation/extension |
| Math functions | Import from host | External function declarations |

**Sources:** [src/CodeGen_WebAssembly.cpp:50-300]()

---

## WebAssembly Execution

### WasmExecutor Runtime Support

The `WasmExecutor` class provides JIT execution of WebAssembly modules using either WABT or V8 engines:

```mermaid
graph TB
    WasmExecutor["WasmExecutor<br/>(src/WasmExecutor.cpp)"]
    
    Compilation["compile()"]
    WasmModule[".wasm Binary"]
    
    WasmExecutor --> Compilation
    Compilation --> WasmModule
    
    WasmModule --> WabtPath["WITH_WABT<br/>wabt::interp::Environment"]
    WasmModule --> V8Path["WITH_V8<br/>v8::Isolate"]
    
    WabtPath --> WabtExec["wabt::interp::Executor"]
    V8Path --> V8Exec["v8::Script::Run()"]
    
    WabtExec --> BDMalloc1["BDMalloc<br/>Memory Manager"]
    V8Exec --> BDMalloc2["BDMalloc<br/>Memory Manager"]
    
    style WasmExecutor fill:#f9f9f9
    style BDMalloc1 fill:#f9f9f9
    style BDMalloc2 fill:#f9f9f9
```

**Sources:** [src/WasmExecutor.cpp:1-100]()

### BDMalloc Memory Management

WebAssembly has a linear memory model requiring custom allocation. The `BDMalloc` class implements a bump-and-deferred-free allocator:

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> BumpAlloc: malloc()
    BumpAlloc --> BumpAlloc: Sequential allocation
    BumpAlloc --> DeferFree: free()
    DeferFree --> DeferFree: Track free blocks
    DeferFree --> Reset: All freed
    Reset --> BumpAlloc: Reuse memory
```

The allocator defers actual memory reclamation until all allocations are freed, which works well for the typical Halide pattern of allocating all buffers, executing the pipeline, then freeing everything.

**Sources:** [src/WasmExecutor.cpp:200-500]()

### WebAssembly JIT Compilation Flow

The complete flow from Halide pipeline to WebAssembly execution:

```mermaid
graph TD
    Pipeline["Halide::Pipeline"]
    Lower["lower() with wasm target"]
    IR["Halide IR (Stmt)"]
    CodeGen["CodeGen_WebAssembly"]
    LLVMIR["LLVM IR Module"]
    LLD["lld -flavor wasm"]
    WasmBin[".wasm binary"]
    
    Pipeline --> Lower
    Lower --> IR
    IR --> CodeGen
    CodeGen --> LLVMIR
    LLVMIR --> LLD
    LLD --> WasmBin
    
    WasmBin --> Load["WasmExecutor::compile()"]
    Load -->|"WABT"| WABT["wabt::ReadModule()"]
    Load -->|"V8"| V8Compile["v8::WasmModuleObject::Compile()"]
    
    WABT --> WABTRun["wabt::interp::Executor::RunExport()"]
    V8Compile --> V8Run["v8::Function::Call()"]
    
    WABTRun --> Results["Buffer results"]
    V8Run --> Results
    
    style CodeGen fill:#f9f9f9
    style WasmExecutor fill:#f9f9f9
```

**Sources:** [src/WasmExecutor.cpp:100-800](), [src/CodeGen_WebAssembly.cpp:1-300]()

---

## C++ Backend Output Formats

### Module Compilation Outputs

When compiling a module with the C++ backend (via `Module::compile()`), multiple output formats are available:

| Output Type | File Extension | Purpose |
|------------|---------------|---------|
| `c_source` | `.cpp` | Standalone C++ implementation |
| `c_header` | `.h` | Function declarations and metadata |
| `schedule` | `.schedule.h` | Debug info about scheduling decisions |
| `stmt` | `.stmt` | IR dump for debugging |
| `registration` | `.registration.cpp` | Generator registration code |

**Sources:** [src/CodeGen_C.cpp:893-1000]()

### External Function Prototype Emission

The C++ backend automatically generates prototypes for external functions called from Halide code:

```mermaid
graph TB
    IRVisitor["ExternCallPrototypes<br/>IRGraphVisitor"]
    
    Code["Halide IR"]
    Code --> IRVisitor
    
    IRVisitor --> CExterns["C externs<br/>Call::Extern"]
    IRVisitor --> CPPExterns["C++ externs<br/>Call::ExternCPlusPlus"]
    IRVisitor --> Destructors["Destructor functions"]
    
    CExterns --> CDecls["emit in extern C block"]
    CPPExterns --> CPPDecls["emit in namespaces"]
    Destructors --> FreeDecls["void fn(void*, void*)"]
    
    style IRVisitor fill:#f9f9f9
```

The system parses namespace-qualified names (e.g., `"mylib::myfunc"`) and generates properly structured namespace declarations.

**Sources:** [src/CodeGen_C.cpp:411-556]()

---

## Integration with Build Systems

### CMake Integration

The C++ backend integrates with CMake through `add_halide_library()`:

```mermaid
graph LR
    Generator["Halide Generator"]
    AddLib["add_halide_library()"]
    GenExec["Generator Executable"]
    Outputs["Output Files"]
    Target["Target Library"]
    
    Generator --> AddLib
    AddLib --> GenExec
    GenExec -->|"execute at build time"| Outputs
    Outputs --> CPP[".cpp file"]
    Outputs --> H[".h file"]
    Outputs --> Runtime["runtime.a"]
    
    CPP --> Compile["Compile .cpp"]
    H --> Compile
    Runtime --> Link["Link library"]
    Compile --> Link
    Link --> Target
    
    style AddLib fill:#f9f9f9
```

When using the C++ backend, the build process:
1. Compiles the generator
2. Executes it to produce `.cpp` and `.h` files
3. Compiles the generated C++ code
4. Links with Halide runtime

**Sources:** [cmake/HalideGeneratorHelpers.cmake:1-100]()

### Python Extension Generation

The C++ backend can generate Python extension code through the `PYTHON_EXTENSION` option:

**Sources:** [src/CodeGen_C.cpp:1500-1800]()

---

## Target-Specific Considerations

### Platform-Specific Code Generation

The C++ backend adapts to different target platforms:

| Target Feature | Impact on Generated Code |
|---------------|-------------------------|
| `NoRuntime` | Omits runtime function declarations |
| `Windows` | Uses `_WIN32` preprocessor guards |
| `CUDA`, `OpenCL`, etc. | Includes device-specific runtime headers |
| Vector ISA | Affects vector typedef implementation selection |

**Sources:** [src/CodeGen_C.cpp:220-318]()

### Handling Type Differences

The backend must reconcile Halide's type system with C++'s:

```mermaid
graph TB
    HalideType["Halide::Type"]
    
    HalideType --> Int["Int(bits,lanes)"]
    HalideType --> UInt["UInt(bits,lanes)"]
    HalideType --> Float["Float(bits,lanes)"]
    HalideType --> Handle["Handle()"]
    
    Int --> CInt["int8_t, int16_t, int32_t, int64_t"]
    UInt --> CUInt["uint8_t, uint16_t, uint32_t, uint64_t"]
    Float --> CFloat["float16_t, float, double"]
    Handle --> CHandle["void*, T* (with cpp_type)"]
    
    CInt --> Vector1["int32x4 (if lanes != 1)"]
    CUInt --> Vector2["uint32x4 (if lanes != 1)"]
    CFloat --> Vector3["float32x4 (if lanes != 1)"]
    
    style HalideType fill:#f9f9f9
```

**Sources:** [src/CodeGen_C.cpp:375-377](), [src/CodeGen_Internal.cpp:1-500]()

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [python_bindings/src/halide/halide_/PyEnums.cpp](python_bindings/src/halide/halide_/PyEnums.cpp)
- [src/Buffer.h](src/Buffer.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/CPlusPlusMangle.cpp](src/CPlusPlusMangle.cpp)
- [src/CPlusPlusMangle.h](src/CPlusPlusMangle.h)
- [src/LLVM_Runtime_Linker.cpp](src/LLVM_Runtime_Linker.cpp)
- [src/Lower.cpp](src/Lower.cpp)
- [src/Target.cpp](src/Target.cpp)
- [src/Target.h](src/Target.h)
- [src/Type.cpp](src/Type.cpp)
- [src/Type.h](src/Type.h)
- [src/runtime/HalideBuffer.h](src/runtime/HalideBuffer.h)
- [src/runtime/HalideRuntime.h](src/runtime/HalideRuntime.h)
- [src/runtime/cl_functions.h](src/runtime/cl_functions.h)
- [src/runtime/cuda.cpp](src/runtime/cuda.cpp)
- [src/runtime/cuda_functions.h](src/runtime/cuda_functions.h)
- [src/runtime/device_interface.cpp](src/runtime/device_interface.cpp)
- [src/runtime/device_interface.h](src/runtime/device_interface.h)
- [src/runtime/metal.cpp](src/runtime/metal.cpp)
- [src/runtime/mini_cl.h](src/runtime/mini_cl.h)
- [src/runtime/mini_cuda.h](src/runtime/mini_cuda.h)
- [src/runtime/opencl.cpp](src/runtime/opencl.cpp)
- [test/correctness/halide_buffer.cpp](test/correctness/halide_buffer.cpp)

</details>



## Purpose and Scope

The Runtime System provides the infrastructure required to execute Halide-generated code. It implements core services including memory management, threading, device abstraction, tracing, and error handling. The runtime is designed to be minimal, customizable, and supports both host (CPU) and device (GPU/DSP) execution.

This page covers the runtime infrastructure that operates during program execution. For information about the compilation process that generates code calling these runtime functions, see [Compilation Pipeline](#4). For details on code generation backends that emit calls to runtime functions, see [Code Generation](#6).

## Runtime API Overview

The runtime exposes a C API defined in `HalideRuntime.h` that provides essential services to generated code. All runtime functions take a `void *user_context` as their first parameter, allowing user data to be threaded through the runtime.

### Core Service Categories

The runtime API is organized into several functional categories:

| Category | Primary Functions | Purpose |
|----------|------------------|---------|
| Memory Allocation | `halide_malloc`, `halide_free` | Host memory management with alignment requirements |
| Threading | `halide_do_par_for`, `halide_do_parallel_tasks` | Parallel execution primitives |
| Error Handling | `halide_error`, `halide_print` | Error reporting and diagnostic output |
| Tracing | `halide_trace` | Runtime tracing for debugging and profiling |
| Device Interface | `halide_device_malloc`, `halide_device_free` | Device memory management abstraction |
| Synchronization | `halide_mutex_lock`, `halide_cond_wait` | Cross-platform synchronization primitives |

Sources: [src/runtime/HalideRuntime.h:1-1000]()

### Function Customization

Runtime functions can be replaced at link time (via weak linkage) or at runtime via setter functions. This allows applications to customize memory allocation, error handling, threading behavior, and other aspects:

```cpp
// Customize memory allocation
halide_set_custom_malloc(my_malloc_fn);
halide_set_custom_free(my_free_fn);

// Customize parallel execution
halide_set_custom_do_par_for(my_parallel_for_fn);

// Customize error handling
halide_set_error_handler(my_error_handler);
```

Sources: [src/runtime/HalideRuntime.h:410-436](), [src/runtime/HalideRuntime.h:165-186]()

## Buffer Representation

### halide_buffer_t Structure

The `halide_buffer_t` is the fundamental data structure for passing image data between Halide code and external code. It describes multi-dimensional arrays with flexible memory layouts.

```mermaid
graph TB
    subgraph "halide_buffer_t"
        BUF["halide_buffer_t"]
        DEV["device: uint64_t"]
        DEVINT["device_interface: halide_device_interface_t*"]
        HOST["host: uint8_t*"]
        FLAGS["flags: uint64_t"]
        TYPE["type: halide_type_t"]
        DIMS["dimensions: int32_t"]
        DIM["dim: halide_dimension_t*"]
        PADDING["padding"]
    end
    
    subgraph "halide_dimension_t"
        DMIN["min: int32_t"]
        DEXTENT["extent: int32_t"]
        DSTRIDE["stride: int32_t"]
        DFLAGS["flags: uint32_t"]
    end
    
    subgraph "halide_type_t"
        TCODE["code: uint8_t"]
        TBITS["bits: uint8_t"]
        TLANES["lanes: uint16_t"]
    end
    
    BUF --> DEV
    BUF --> DEVINT
    BUF --> HOST
    BUF --> FLAGS
    BUF --> TYPE
    BUF --> DIMS
    BUF --> DIM
    
    TYPE --> TCODE
    TYPE --> TBITS
    TYPE --> TLANES
    
    DIM --> DMIN
    DIM --> DEXTENT
    DIM --> DSTRIDE
    DIM --> DFLAGS
```

**Structure of halide_buffer_t and related types**

The buffer structure contains:
- **device**: Opaque device handle (0 if host-only)
- **device_interface**: Pointer to device interface implementation
- **host**: Pointer to host memory
- **flags**: Bit flags for dirty state tracking (`host_dirty`, `device_dirty`)
- **type**: Element type descriptor (code, bits, lanes)
- **dimensions**: Number of dimensions
- **dim**: Array of dimension descriptors (min, extent, stride)

Sources: [src/runtime/HalideRuntime.h:630-707]()

### halide_type_t Encoding

The `halide_type_t` structure encodes element types in 32 bits:

- **code** (8 bits): Type category (int=0, uint=1, float=2, handle=3, bfloat=4)
- **bits** (8 bits): Bits per element (8, 16, 32, 64)
- **lanes** (16 bits): Vector width (1 for scalar)

Sources: [src/runtime/HalideRuntime.h:476-571]()

### Buffer C++ Wrapper

The `Halide::Runtime::Buffer` template provides a type-safe C++ interface over `halide_buffer_t`:

```cpp
template<typename T = void, int Dims = AnyDims, int InClassDimStorage = 4>
class Buffer {
    halide_buffer_t buf;
    halide_dimension_t shape[InClassDimStorage];
    AllocationHeader *alloc;
    DeviceRefCount *dev_ref_count;
    // ...
};
```

The wrapper provides:
- **Automatic memory management** via reference counting
- **Type safety** for element access
- **Convenient constructors** from dimensions or existing memory
- **Dimension manipulation** (crop, slice, transpose, embed)
- **Copy operations** with layout transformation
- **Device memory management** helper methods

Sources: [src/runtime/HalideBuffer.h:195-328]()

## Device Interface Abstraction

The runtime provides a unified abstraction for device memory management across different GPU/accelerator APIs through the `halide_device_interface_t` system.

```mermaid
graph TB
    subgraph "Application Code"
        APP["User Code"]
        GENPIPE["Generated Pipeline"]
    end
    
    subgraph "Device Interface API"
        DEVMALLOC["halide_device_malloc()"]
        DEVFREE["halide_device_free()"]
        COPYHOST["halide_copy_to_host()"]
        COPYDEV["halide_copy_to_device()"]
        DEVSYNC["halide_device_sync()"]
    end
    
    subgraph "halide_device_interface_t"
        INTERFACE["device_interface"]
        IMPL["impl: halide_device_interface_impl_t*"]
    end
    
    subgraph "Backend Implementations"
        OCLIMPL["opencl_device_interface"]
        CUDAIMPL["cuda_device_interface"]
        MTLIMPL["metal_device_interface"]
        VKIMPL["vulkan_device_interface"]
        WGPUIMPL["webgpu_device_interface"]
    end
    
    subgraph "Backend-Specific Context"
        OCLCTX["cl_context<br/>cl_command_queue"]
        CUDACTX["CUcontext<br/>CUstream"]
        MTLCTX["mtl_device<br/>mtl_command_queue"]
    end
    
    APP --> DEVMALLOC
    GENPIPE --> DEVMALLOC
    APP --> COPYHOST
    
    DEVMALLOC --> INTERFACE
    DEVFREE --> INTERFACE
    COPYHOST --> INTERFACE
    COPYDEV --> INTERFACE
    DEVSYNC --> INTERFACE
    
    INTERFACE --> IMPL
    
    IMPL -.implements.-> OCLIMPL
    IMPL -.implements.-> CUDAIMPL
    IMPL -.implements.-> MTLIMPL
    IMPL -.implements.-> VKIMPL
    IMPL -.implements.-> WGPUIMPL
    
    OCLIMPL --> OCLCTX
    CUDAIMPL --> CUDACTX
    MTLIMPL --> MTLCTX
```

**Device interface abstraction architecture**

### halide_device_interface_impl_t

Each device backend implements the `halide_device_interface_impl_t` structure with function pointers for device operations:

```cpp
struct halide_device_interface_impl_t {
    void (*use_module)();
    void (*release_module)();
    int (*device_malloc)(void *user_context, halide_buffer_t *buf);
    int (*device_free)(void *user_context, halide_buffer_t *buf);
    int (*device_sync)(void *user_context, halide_buffer_t *buf);
    int (*device_release)(void *user_context);
    int (*copy_to_host)(void *user_context, halide_buffer_t *buf);
    int (*copy_to_device)(void *user_context, halide_buffer_t *buf);
    // ... additional operations
};
```

Sources: [src/runtime/device_interface.h:8-50]()

### Device State Tracking

Buffers track their device state using flags in the `halide_buffer_t`:
- **host_dirty**: Host memory has been modified
- **device_dirty**: Device memory has been modified

The runtime automatically manages synchronization:
- `halide_copy_to_host()` copies from device to host if `device_dirty` is set
- `halide_copy_to_device()` copies from host to device if `host_dirty` is set
- Operations clear the corresponding dirty flag after successful copy

Sources: [src/runtime/device_interface.cpp:30-54]()

### Device Backend Implementations

Each GPU/accelerator API has its own runtime module implementing the device interface:

| Backend | Implementation File | Context Type | Key Functions |
|---------|-------------------|--------------|---------------|
| OpenCL | `runtime/opencl.cpp` | `cl_context`, `cl_command_queue` | `halide_opencl_acquire_context` |
| CUDA | `runtime/cuda.cpp` | `CUcontext`, `CUstream` | `halide_cuda_acquire_context` |
| Metal | `runtime/metal.cpp` | `mtl_device`, `mtl_command_queue` | `halide_metal_acquire_context` |
| Vulkan | `runtime/vulkan.cpp` | `VkInstance`, `VkDevice` | `halide_vulkan_acquire_context` |
| WebGPU | `runtime/webgpu.cpp` | `WGPUDevice`, `WGPUQueue` | `halide_webgpu_acquire_context` |

Each backend dynamically loads its API library (e.g., `libOpenCL.so`, `nvcuda.dll`) and resolves function pointers via `halide_get_symbol()`.

Sources: [src/runtime/opencl.cpp:28-80](), [src/runtime/cuda.cpp:34-102](), [src/runtime/metal.cpp:1-50]()

## Memory Management

### Host Memory Allocation

The runtime requires aligned allocations for vector operations. Default alignment is 128 bytes (configurable via `HALIDE_RUNTIME_BUFFER_ALLOCATION_ALIGNMENT`).

**AllocationHeader Structure:**
```cpp
struct AllocationHeader {
    void (*deallocate_fn)(void *);
    std::atomic<int> ref_count;  // Starts at 1
};
```

The header is prepended to allocations to track:
- Custom deallocator function pointer
- Reference count for shared ownership

Sources: [src/runtime/HalideBuffer.h:164-174]()

### Device Memory Management

Device allocations use the `DeviceRefCount` structure:

```cpp
struct DeviceRefCount {
    std::atomic<int> count{1};
    BufferDeviceOwnership ownership;
};

enum struct BufferDeviceOwnership : int {
    Allocated,              // Call halide_device_free
    WrappedNative,          // Call halide_device_detach_native
    Unmanaged,              // No cleanup
    AllocatedDeviceAndHost, // Call device_and_host_free
    Cropped,                // Call halide_device_release_crop
};
```

The ownership mode determines cleanup behavior when reference count reaches zero.

Sources: [src/runtime/HalideBuffer.h:176-192]()

### Memory Allocation Alignment

Generated code requires specific alignment guarantees:
- **x86/x86_64**: 64-byte alignment (AVX-512)
- **ARM/AArch64**: 32-byte alignment (NEON)
- **General default**: 128-byte alignment

The runtime uses platform-specific allocation:
- POSIX: `posix_aligned_alloc()` or `aligned_alloc()`
- Windows: `_aligned_malloc()` / `_aligned_free()`
- Fallback: Over-allocate and manually align

Sources: [src/runtime/HalideBuffer.h:46-115]()

## Threading and Parallel Execution

### Thread Pool Interface

The runtime provides a default thread pool implementation that can be replaced:

```cpp
// Parallel for loop
int halide_do_par_for(void *user_context,
                      halide_task_t task,
                      int min, int size,
                      uint8_t *closure);

// Task graph execution
int halide_do_parallel_tasks(void *user_context,
                             int num_tasks,
                             halide_parallel_task_t *tasks,
                             void *task_parent);
```

Sources: [src/runtime/HalideRuntime.h:220-325]()

### Task System

The `halide_parallel_task_t` structure describes parallel tasks with dependencies:

```cpp
struct halide_parallel_task_t {
    halide_loop_task_t fn;           // Task function
    uint8_t *closure;                // Closure data
    const char *name;                // For debugging
    halide_semaphore_acquire_t *semaphores;  // Dependencies
    int num_semaphores;
    int min, extent;                 // Iteration range
    int min_threads;                 // Resource requirement
    bool serial;                     // Serial execution flag
};
```

The runtime schedules tasks respecting:
- **Semaphore dependencies** between tasks
- **Minimum thread requirements** to avoid deadlock
- **Serial execution constraints** for producer-consumer relationships

Sources: [src/runtime/HalideRuntime.h:272-315]()

### Customization Points

Applications can customize parallel execution at multiple levels:

```cpp
// Replace entire parallel runtime
halide_set_custom_parallel_runtime(
    custom_do_par_for,
    custom_do_task,
    custom_do_loop_task,
    custom_do_parallel_tasks,
    custom_semaphore_init,
    custom_semaphore_try_acquire,
    custom_semaphore_release
);

// Set thread pool size
halide_set_num_threads(num_threads);

// Shutdown thread pool
halide_shutdown_thread_pool();
```

Sources: [src/runtime/HalideRuntime.h:354-408]()

## Error Handling and Tracing

### Error Handling

The runtime provides a customizable error reporting mechanism:

```cpp
// Default error handler prints to stderr
void halide_error(void *user_context, const char *message);

// Applications can install custom handlers
halide_error_handler_t halide_set_error_handler(halide_error_handler_t handler);
```

Error codes are returned as `int` values from runtime functions:
- `halide_error_code_success = 0`
- `halide_error_code_generic_error = -1`
- Device-specific error codes (negative values)

Sources: [src/runtime/HalideRuntime.h:174-186]()

### Tracing System

The tracing system records execution events for debugging and profiling:

```cpp
struct halide_trace_event_t {
    const char *func;              // Function name
    void *value;                   // Load/store value
    int32_t *coordinates;          // Access coordinates
    const char *trace_tag;         // User-defined tag
    halide_type_t type;           // Value type
    halide_trace_event_code_t event;  // Event type
    int32_t parent_id;            // Parent event ID
    // ...
};

enum halide_trace_event_code_t {
    halide_trace_load = 0,
    halide_trace_store = 1,
    halide_trace_begin_realization = 2,
    halide_trace_end_realization = 3,
    halide_trace_produce = 4,
    halide_trace_end_produce = 5,
    halide_trace_consume = 6,
    halide_trace_end_consume = 7,
    halide_trace_begin_pipeline = 8,
    halide_trace_end_pipeline = 9,
    halide_trace_tag = 10
};
```

Tracing is enabled via target features:
- `Target::TraceLoads` - Trace all load operations
- `Target::TraceStores` - Trace all store operations
- `Target::TraceRealizations` - Trace buffer realizations
- `Target::TracePipeline` - Trace pipeline boundaries

Sources: [src/runtime/HalideRuntime.h:577-667]()

## Runtime Module Compilation and Linking

### Runtime Components

The runtime consists of two types of modules:

1. **C++ Runtime Components** (`RUNTIME_CPP_COMPONENTS`):
   - Compiled separately for 32-bit and 64-bit targets
   - Compiled with/without debug symbols
   - Examples: `opencl`, `cuda`, `metal`, `halide_buffer_t`, `posix_threads`

2. **LLVM Bitcode Modules** (`RUNTIME_LL_COMPONENTS`):
   - Architecture-specific optimized code
   - Examples: `x86`, `x86_sse41`, `x86_avx`, `arm`, `aarch64`, `ptx_dev`

Sources: [Makefile:819-933]()

### Compilation Process

```mermaid
graph LR
    subgraph "Runtime Source"
        CPPSRC["runtime/*.cpp"]
        LLSRC["runtime/*.ll"]
    end
    
    subgraph "Build Process"
        CLANG["clang<br/>-std=c++17 -ffreestanding"]
        LLVMAS["llvm-as"]
        BINARY2CPP["binary2cpp"]
    end
    
    subgraph "Intermediate"
        BC["*.bc<br/>(bitcode)"]
        CPPEMBED["initmod_*.cpp<br/>(embedded)"]
    end
    
    subgraph "libHalide"
        INITMOD["initmod objects"]
        LLVMLINK["LLVM_Runtime_Linker"]
    end
    
    CPPSRC --> CLANG
    LLSRC --> LLVMAS
    
    CLANG --> BC
    LLVMAS --> BC
    
    BC --> BINARY2CPP
    BINARY2CPP --> CPPEMBED
    
    CPPEMBED --> INITMOD
    INITMOD --> LLVMLINK
```

**Runtime module compilation pipeline**

Runtime modules are:
1. **Compiled to LLVM bitcode** with specific flags:
   - `-std=c++17 -ffreestanding -fno-exceptions -fno-rtti`
   - `-fno-threadsafe-statics` (avoids thread-safe static initialization)
   - Architecture-specific optimizations

2. **Embedded into libHalide** via `binary2cpp` tool:
   - Converts bitcode to C++ byte arrays
   - Creates `halide_internal_initmod_<name>[]` symbols
   - Allows libHalide to access runtime bitcode at compile-time

3. **Linked into generated code** by `LLVM_Runtime_Linker`:
   - Selects appropriate runtime modules based on target
   - Links bitcode into generated LLVM module
   - Resolves runtime function references

Sources: [Makefile:1098-1227](), [src/LLVM_Runtime_Linker.cpp:13-28]()

### Runtime Linking

The `LLVM_Runtime_Linker` component manages runtime module selection and linking:

```cpp
// Declared symbols for embedded runtime modules
#define DECLARE_INITMOD(mod) \
    extern "C" unsigned char halide_internal_initmod_##mod[]; \
    extern "C" int halide_internal_initmod_##mod##_length;

// Helper to parse embedded bitcode
std::unique_ptr<llvm::Module> parse_bitcode_file(
    llvm::StringRef buf,
    llvm::LLVMContext *context,
    const char *id);
```

During code generation, the compiler:
1. Determines required runtime modules based on `Target`
2. Parses embedded bitcode into LLVM modules
3. Links modules into generated code's LLVM module
4. Eliminates unused runtime functions via dead code elimination

Sources: [src/LLVM_Runtime_Linker.cpp:33-95]()

### Target-Specific Module Selection

Different targets require different runtime modules:

| Target Feature | Runtime Modules Required |
|----------------|-------------------------|
| `Target::CUDA` | `cuda`, `cuda_functions`, `ptx_dev` |
| `Target::OpenCL` | `opencl`, `opencl_functions` |
| `Target::Metal` | `metal`, `metal_objc_arm` or `metal_objc_x86` |
| `Target::HVX` | `hexagon_host`, `hexagon_dma`, `hvx_128` |
| `Target::X86` with AVX2 | `x86`, `x86_avx`, `x86_avx2` |
| Threading enabled | `posix_threads` or `windows_threads` |
| 64-bit target | `*_64` variants |
| Debug mode | `*_debug` variants |

Sources: [src/LLVM_Runtime_Linker.cpp:112-335]()

---

# Page: Core Runtime and Buffer API

# Core Runtime and Buffer API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [python_bindings/src/halide/halide_/PyEnums.cpp](python_bindings/src/halide/halide_/PyEnums.cpp)
- [src/Buffer.h](src/Buffer.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/CPlusPlusMangle.cpp](src/CPlusPlusMangle.cpp)
- [src/CPlusPlusMangle.h](src/CPlusPlusMangle.h)
- [src/LLVM_Runtime_Linker.cpp](src/LLVM_Runtime_Linker.cpp)
- [src/Lower.cpp](src/Lower.cpp)
- [src/Target.cpp](src/Target.cpp)
- [src/Target.h](src/Target.h)
- [src/Type.cpp](src/Type.cpp)
- [src/Type.h](src/Type.h)
- [src/runtime/HalideBuffer.h](src/runtime/HalideBuffer.h)
- [src/runtime/HalideRuntime.h](src/runtime/HalideRuntime.h)
- [test/correctness/halide_buffer.cpp](test/correctness/halide_buffer.cpp)

</details>



## Overview

The Halide runtime system provides the C API and runtime support infrastructure that generated Halide code depends on during execution. This system is defined primarily in `HalideRuntime.h` and includes:

- **Buffer management**: The `halide_buffer_t` structure and associated operations
- **Memory allocation**: Customizable allocators (`halide_malloc`, `halide_free`)
- **Threading**: Parallel execution primitives (`halide_do_par_for`, `halide_do_parallel_tasks`)
- **Error handling**: Print and error reporting functions (`halide_print`, `halide_error`)
- **Tracing**: Runtime tracing infrastructure for debugging and profiling
- **Device abstraction**: Integration with device interfaces (detailed in page 7.2)
- **User context**: A mechanism to thread user-provided data through runtime calls

All runtime functions accept a `void *user_context` parameter as their first argument, allowing user code to pass context through the runtime. These functions can be customized either through weak linking (on supported platforms) or through explicit setter functions like `halide_set_custom_malloc()`.

Sources: [src/runtime/HalideRuntime.h:1-157](), [src/runtime/HalideRuntime.h:427-436]()

## halide_buffer_t Structure

The `halide_buffer_t` structure is the fundamental C-level representation of multi-dimensional arrays in Halide. Generated Halide code operates on this structure, and it is defined in `HalideRuntime.h`.

**Core Structure of halide_buffer_t**

```mermaid
classDiagram
    class halide_buffer_t {
        +uint64_t device
        +halide_device_interface_t* device_interface
        +uint8_t* host
        +uint64_t flags
        +halide_type_t type
        +int32_t dimensions
        +halide_dimension_t* dim
        +void* padding
    }
    
    class halide_dimension_t {
        +int32_t min
        +int32_t extent
        +int32_t stride
        +uint32_t flags
    }
    
    class halide_type_t {
        +halide_type_code_t code
        +uint8_t bits
        +uint16_t lanes
    }
    
    halide_buffer_t --> "dimensions" halide_dimension_t : dim array
    halide_buffer_t --> halide_type_t : type
```

**Key Fields:**

| Field | Description |
|-------|-------------|
| `host` | Pointer to host memory (CPU-accessible) |
| `device` | Opaque handle to device memory (GPU, DSP, etc.) |
| `device_interface` | Pointer to device interface vtable (see page 7.2) |
| `dimensions` | Number of dimensions in the array |
| `dim` | Array of `halide_dimension_t` describing each dimension's min, extent, and stride |
| `type` | `halide_type_t` describing element type (int/uint/float/handle, bits, lanes) |
| `flags` | Status bits (host_dirty, device_dirty, etc.) |

Each dimension has:
- `min`: Minimum coordinate value
- `extent`: Number of elements along this dimension
- `stride`: Step in elements between consecutive coordinates

The buffer's total size and layout are determined by these dimensional parameters. The `stride` values allow for non-contiguous memory layouts, transpositions, and views.

Sources: [src/runtime/HalideRuntime.h:681-751](), [src/runtime/HalideRuntime.h:653-680](), [src/runtime/HalideRuntime.h:476-571]()

## Memory Allocation Functions

The Halide runtime provides customizable memory allocation functions that generated code uses to allocate buffer memory.

**Core Memory Functions**

```mermaid
flowchart TD
    GeneratedCode["Generated Halide Code"] -->|"needs memory"| halide_malloc["halide_malloc(user_context, size)"]
    halide_malloc -->|"calls"| CustomMalloc["Custom malloc implementation"]
    CustomMalloc -->|"returns"| AlignedMemory["Aligned Memory Block"]
    
    GeneratedCode -->|"done with memory"| halide_free["halide_free(user_context, ptr)"]
    halide_free -->|"calls"| CustomFree["Custom free implementation"]
    
    UserCode["User Code"] -->|"configure"| halide_set_custom_malloc["halide_set_custom_malloc()"]
    UserCode -->|"configure"| halide_set_custom_free["halide_set_custom_free()"]
    
    halide_set_custom_malloc -.->|"replaces"| CustomMalloc
    halide_set_custom_free -.->|"replaces"| CustomFree
```

| Function | Purpose |
|----------|---------|
| `halide_malloc(user_context, size)` | Allocate `size` bytes of memory, aligned appropriately for vector operations |
| `halide_free(user_context, ptr)` | Free memory previously allocated by `halide_malloc` |
| `halide_default_malloc(user_context, size)` | Default implementation using system malloc with alignment |
| `halide_default_free(user_context, ptr)` | Default implementation using system free |
| `halide_set_custom_malloc(malloc_fn)` | Replace the default malloc with a custom implementation |
| `halide_set_custom_free(free_fn)` | Replace the default free with a custom implementation |

**Alignment Requirements:**

The default `halide_malloc` returns pointers aligned to 64 bytes on x86 and 32 bytes on ARM, sufficient for SIMD operations. Additionally:
- Allocated size is rounded up to a multiple of the alignment
- It is safe to read at least 8 bytes before and after the allocated region

Users can provide custom allocators to:
- Use a memory pool or arena allocator
- Track allocations for debugging
- Integrate with application-specific memory management

Sources: [src/runtime/HalideRuntime.h:410-436](), [src/runtime/posix_allocator.cpp:1-40]()

## Threading System

The Halide runtime provides parallel execution primitives that generated code uses to parallelize loops and tasks.

**Parallel Execution Overview**

```mermaid
flowchart TD
    GeneratedCode["Generated Halide Code"] -->|"parallel loop"| halide_do_par_for["halide_do_par_for(user_context, task, min, size, closure)"]
    GeneratedCode -->|"complex parallelism"| halide_do_parallel_tasks["halide_do_parallel_tasks(user_context, num_tasks, tasks, task_parent)"]
    
    halide_do_par_for -->|"creates"| ThreadPool["Thread Pool"]
    ThreadPool -->|"distributes"| Workers["Worker Threads"]
    Workers -->|"execute"| TaskFunction["halide_task_t(user_context, task_number, closure)"]
    
    halide_do_parallel_tasks -->|"manages"| Semaphores["halide_semaphore_t"]
    halide_do_parallel_tasks -->|"schedules"| ParallelTasks["halide_parallel_task_t[]"]
    ParallelTasks -->|"execute"| LoopTasks["halide_loop_task_t functions"]
```

**Key Threading Functions:**

| Function | Purpose |
|----------|---------|
| `halide_do_par_for(user_context, task, min, size, closure)` | Execute a task function in parallel over range [min, min+size) |
| `halide_do_parallel_tasks(user_context, num_tasks, tasks, task_parent)` | Execute multiple tasks with dependencies (using semaphores) |
| `halide_do_task(user_context, task, idx, closure)` | Execute a single task (used by default par_for implementation) |
| `halide_do_loop_task(user_context, loop_task, min, extent, closure, task_parent)` | Execute a loop task over a range |
| `halide_shutdown_thread_pool()` | Release thread pool resources |
| `halide_set_num_threads(n)` | Set number of threads in the pool |
| `halide_get_num_threads()` | Get current thread count |

**Task Types:**

```c
// Simple task: executes for a single task number
typedef int (*halide_task_t)(void *user_context, int task_number, uint8_t *closure);

// Loop task: executes over a range [min, min+extent)
typedef int (*halide_loop_task_t)(void *user_context, int min, int extent, 
                                  uint8_t *closure, void *task_parent);
```

**Parallel Task Structure:**

The `halide_parallel_task_t` structure is used for complex parallel execution with dependencies:

```c
struct halide_parallel_task_t {
    halide_loop_task_t fn;                     // Function to call
    uint8_t *closure;                          // Closure data
    const char *name;                          // For debugging
    halide_semaphore_acquire_t *semaphores;    // Dependencies
    int num_semaphores;                        // Number of dependencies
    int min, extent;                           // Range to execute
    int min_threads;                           // Minimum threads needed
    bool serial;                               // Must execute serially?
};
```

This allows expressing producer-consumer relationships and nested parallelism with dependencies.

**Customization:**

Users can replace the default threading implementation:

```cpp
halide_set_custom_do_par_for(my_par_for_impl);
halide_set_custom_do_parallel_tasks(my_parallel_tasks_impl);
```

Sources: [src/runtime/HalideRuntime.h:220-382](), [src/runtime/posix_threads.cpp:1-500]()

## Error Handling and Printing

The runtime provides functions for printing messages and handling errors.

**Print and Error Functions**

```mermaid
flowchart TD
    GeneratedCode["Generated Halide Code"] -->|"error condition"| halide_error["halide_error(user_context, message)"]
    GeneratedCode -->|"print/trace"| halide_print["halide_print(user_context, message)"]
    
    halide_error -->|"calls"| ErrorHandler["halide_error_handler_t"]
    ErrorHandler -->|"default"| DefaultError["halide_default_error(user_context, message)"]
    DefaultError -->|"prints to"| Stderr["stderr"]
    
    halide_print -->|"calls"| PrintHandler["halide_print_t"]
    PrintHandler -->|"default"| DefaultPrint["halide_default_print(user_context, message)"]
    DefaultPrint -->|"prints to"| Stdout["stdout"]
    
    UserCode["User Code"] -->|"customize"| halide_set_error_handler["halide_set_error_handler()"]
    UserCode -->|"customize"| halide_set_custom_print["halide_set_custom_print()"]
    
    halide_set_error_handler -.->|"replaces"| ErrorHandler
    halide_set_custom_print -.->|"replaces"| PrintHandler
```

| Function | Purpose |
|----------|---------|
| `halide_print(user_context, msg)` | Print a message (used by print() and tracing) |
| `halide_error(user_context, msg)` | Report a runtime error |
| `halide_default_print(user_context, msg)` | Default print implementation (writes to stdout) |
| `halide_default_error(user_context, msg)` | Default error handler (prints to stderr and aborts) |
| `halide_set_custom_print(print_fn)` | Replace print handler |
| `halide_set_error_handler(error_fn)` | Replace error handler |

**Error Conditions:**

Generated Halide code calls `halide_error` for runtime errors including:
- Bounds checking failures (when bounds checks are enabled)
- Buffer dimension/type mismatches
- Device operation failures
- Out-of-memory conditions
- Constraint violations (e.g., split factor checks)

Custom error handlers enable:
- Logging to application-specific logging systems
- Throwing exceptions (in C++ code)
- Graceful error recovery
- Error reporting through alternative channels

Sources: [src/runtime/HalideRuntime.h:161-186](), [src/runtime/posix_print.cpp:1-20](), [src/runtime/errors.cpp:1-50]()

## Tracing System

The Halide runtime includes a tracing infrastructure for debugging and profiling. When tracing features are enabled (via Target flags), generated code emits trace events.

**Trace Event Flow**

```mermaid
flowchart TD
    GeneratedCode["Generated Code with Tracing"] -->|"emits"| TraceEvent["halide_trace_event_t"]
    
    TraceEvent -->|"calls"| halide_trace["halide_trace(user_context, event)"]
    
    halide_trace -->|"forwards to"| TraceHandler["halide_trace_t function"]
    
    TraceHandler -->|"default"| DefaultTrace["halide_default_trace()"]
    DefaultTrace -->|"prints to"| Stdout["stdout"]
    
    UserCode["User Code"] -->|"customize"| halide_set_custom_trace["halide_set_custom_trace()"]
    halide_set_custom_trace -.->|"replaces"| TraceHandler
```

**Trace Event Structure:**

```c
struct halide_trace_event_t {
    const char *func;                    // Function name
    void *value;                         // Loaded/stored value
    int32_t *coordinates;                // Access coordinates or realization bounds
    const char *trace_tag;               // User-defined tag (for halide_trace_tag events)
    halide_type_t type;                  // Data type
    halide_trace_event_code_t event;     // Event type
    int32_t parent_id;                   // Parent event ID
    int32_t value_index;                 // For multi-value traces
    int32_t dimensions;                  // Number of dimensions
};
```

**Trace Event Types:**

| Event Code | Description |
|-----------|-------------|
| `halide_trace_load` | Memory load operation |
| `halide_trace_store` | Memory store operation |
| `halide_trace_begin_realization` | Start of a realization (allocation region) |
| `halide_trace_end_realization` | End of a realization |
| `halide_trace_produce` | Start producing a Func |
| `halide_trace_end_produce` | Finish producing a Func |
| `halide_trace_consume` | Start consuming from a Func |
| `halide_trace_end_consume` | Finish consuming from a Func |
| `halide_trace_begin_pipeline` | Pipeline execution start |
| `halide_trace_end_pipeline` | Pipeline execution end |
| `halide_trace_tag` | User-defined trace point |

**Enabling Tracing:**

Tracing is controlled by Target features:
- `Target::TraceLoads` - trace all loads
- `Target::TraceStores` - trace all stores
- `Target::TraceRealizations` - trace realizations
- `Target::TracePipeline` - trace pipeline begin/end

Custom trace handlers can:
- Visualize execution patterns
- Profile memory access patterns
- Debug computation correctness
- Record execution for replay/analysis

Sources: [src/runtime/HalideRuntime.h:577-629](), [src/runtime/tracing.cpp:1-200](), [src/Tracing.cpp:1-300]()

## User Context

All Halide runtime functions accept a `void *user_context` parameter as their first argument. This mechanism allows threading user-provided data through the entire runtime call stack.

**User Context Flow**

```mermaid
flowchart LR
    UserApp["User Application"] -->|"passes"| UserContext["void *user_context"]
    UserContext -->|"to"| GeneratedFunc["Generated Halide Function"]
    GeneratedFunc -->|"passes through"| RuntimeFuncs["Runtime Functions"]
    
    RuntimeFuncs --> halide_malloc
    RuntimeFuncs --> halide_error
    RuntimeFuncs --> halide_trace
    RuntimeFuncs --> device_malloc
    
    halide_malloc -->|"receives"| UserContext
    halide_error -->|"receives"| UserContext
    halide_trace -->|"receives"| UserContext
    device_malloc -->|"receives"| UserContext
```

**Usage:**

The user context is automatically passed through:
1. Generated pipeline entry points (if `Target::UserContext` feature is enabled)
2. All runtime function calls from generated code
3. Custom handler callbacks (malloc, error, trace, etc.)

This enables:
- **Thread-local data**: Pass thread-specific context without thread-local storage
- **Request tracking**: Associate runtime operations with specific requests
- **Resource management**: Pass allocators or resource pools
- **Logging context**: Include request IDs or correlation IDs in logs

**Example:**

```cpp
// Enable user context in target
Target t = get_host_target();
t.set_feature(Target::UserContext);

// Generated function will have signature:
// int pipeline(void *user_context, halide_buffer_t *input, halide_buffer_t *output);

// Pass context to pipeline
MyContext ctx = {...};
pipeline(&ctx, input, output);

// Custom handlers receive the context
void my_error(void *user_context, const char *msg) {
    MyContext *ctx = (MyContext *)user_context;
    ctx->logger->error(msg);
}
```

Sources: [src/runtime/HalideRuntime.h:130-156](), [src/DeviceArgument.cpp:1-100]()

## Runtime::Buffer Wrapper

The `Halide::Runtime::Buffer<T, Dims, InClassDimStorage>` class is a C++ wrapper around `halide_buffer_t` that provides:
- Type-safe access to buffer elements
- RAII memory management with reference counting
- Convenient methods for buffer manipulation

This class is defined in `HalideBuffer.h` and is suitable for use in both AOT (ahead-of-time) and JIT (just-in-time) contexts.

**Buffer Architecture**

```mermaid
classDiagram
    class halide_buffer_t {
        +uint8_t* host
        +uint64_t device
        +halide_device_interface_t* device_interface
        +int32_t dimensions
        +halide_dimension_t* dim
        +halide_type_t type
    }
    
    class Runtime_Buffer~T,Dims~ {
        +halide_buffer_t buf
        +halide_dimension_t shape[InClassDimStorage]
        +AllocationHeader* alloc
        +DeviceRefCount* dev_ref_count
        +T& operator()(int x, ...)
        +allocate()
        +deallocate()
        +copy_to_device()
        +copy_to_host()
    }
    
    class AllocationHeader {
        +void (*deallocate_fn)(void*)
        +std::atomic<int> ref_count
    }
    
    class DeviceRefCount {
        +std::atomic<int> count
        +BufferDeviceOwnership ownership
    }
    
    Runtime_Buffer~T,Dims~ --> halide_buffer_t : wraps
    Runtime_Buffer~T,Dims~ --> AllocationHeader : manages
    Runtime_Buffer~T,Dims~ --> DeviceRefCount : manages
```

**Template Parameters:**

- `T`: Element type (use `void` for type-erased buffers)
- `Dims`: Number of dimensions (use `AnyDims` for runtime-determined dimensionality)
- `InClassDimStorage`: Number of dimensions to store inline (defaults to 4)

**Key Operations:**

| Operation | Description |
|-----------|-------------|
| `operator()(int x, ...)` | Access element at coordinates |
| `allocate()` | Allocate host memory |
| `deallocate()` | Free host memory |
| `for_each_element(lambda)` | Iterate over all elements |
| `fill(value)` | Fill with constant value |
| `copy_from(other)` | Copy data from another buffer |
| `crop(dim, min, extent)` | Create cropped view |
| `slice(dim, pos)` | Reduce dimensions by fixing one coordinate |
| `embed(dim, pos)` | Add a dimension |

**Memory Management:**

Reference counting ensures safe memory management:
- `incref()`: Increment host and device reference counts
- `decref()`: Decrement reference counts, freeing memory when count reaches zero

Memory is allocated with proper alignment (controlled by `HALIDE_RUNTIME_BUFFER_ALLOCATION_ALIGNMENT`). Custom allocators can be set via `Buffer<>::set_default_allocate_fn()` and `Buffer<>::set_default_deallocate_fn()`.

Sources: [src/runtime/HalideBuffer.h:195-286](), [src/runtime/HalideBuffer.h:895-970]()

## Device Memory Operations

Device memory operations allow buffers to be used with accelerators (GPUs, DSPs). The `halide_buffer_t` structure supports both host and device memory simultaneously.

**Device Operation Functions**

```mermaid
flowchart TD
    Buffer["halide_buffer_t"] -->|"allocate"| device_malloc["device_interface->device_malloc()"]
    Buffer -->|"copy to device"| copy_to_device["device_interface->copy_to_device()"]
    Buffer -->|"copy to host"| copy_to_host["device_interface->copy_to_host()"]
    Buffer -->|"sync"| device_sync["device_interface->device_sync()"]
    Buffer -->|"free"| device_free["device_interface->device_free()"]
    
    copy_to_device -->|"sets"| DeviceDirty["device_dirty flag"]
    copy_to_host -->|"sets"| HostDirty["host_dirty flag"]
    
    device_malloc --> DeviceMemory["Device Memory"]
    copy_to_device --> DeviceMemory
    copy_to_host --> HostMemory["Host Memory"]
```

Key operations exposed by `Runtime::Buffer`:

| Method | Description |
|--------|-------------|
| `device_malloc(device_interface)` | Allocate memory on device |
| `copy_to_device(device_interface)` | Copy host data to device |
| `copy_to_host()` | Copy device data to host |
| `device_sync()` | Ensure consistency between host and device |
| `device_free()` | Free device memory |
| `set_host_dirty()` / `set_device_dirty()` | Mark which copy is current |

**Dirty Flag Management:**

The runtime tracks which version of data is current using flags in `halide_buffer_t.flags`:
- `halide_buffer_flag_host_dirty`: Host data has been modified
- `halide_buffer_flag_device_dirty`: Device data has been modified

These flags ensure that copies only occur when necessary. The runtime automatically manages these flags during device operations.

For detailed information on device interfaces and GPU runtime implementations, see page 7.2 (Device Interface Abstraction) and page 7.3 (GPU Runtime Implementations).

Sources: [src/runtime/HalideBuffer.h:1064-1157](), [src/runtime/HalideRuntime.h:753-950]()

## Buffer Views and Manipulation

`Runtime::Buffer` provides operations to create views of existing buffers without copying data. These operations modify the dimensional metadata while sharing the underlying memory.

**View Operations**

```mermaid
flowchart LR
    Original["Original Buffer"] --> crop["crop(dim, min, extent)"]
    Original --> slice["slice(dim, pos)"]
    Original --> embed["embed(dim, pos)"]
    Original --> transpose["transpose(dim1, dim2)"]
    
    crop --> CroppedView["Cropped View"]
    slice --> SlicedView["Sliced View (dims-1)"]
    embed --> EmbeddedView["Embedded View (dims+1)"]
    transpose --> TransposedView["Transposed View"]
    
    CroppedView -.->|"shares"| Memory["Underlying Memory"]
    SlicedView -.->|"shares"| Memory
    EmbeddedView -.->|"shares"| Memory
    TransposedView -.->|"shares"| Memory
```

**Key Operations:**

| Operation | Effect | Example |
|-----------|--------|---------|
| `crop(dim, min, extent)` | Subset along dimension | `buf.crop(0, 10, 50)` - elements 10-59 on dim 0 |
| `slice(dim, pos)` | Fix coordinate, reduce dimensions | `buf.slice(2, 5)` - fix dim 2 at 5, now (N-1)D |
| `embed(dim, pos)` | Add dimension at position | `buf.embed(1, 0)` - insert dim at position 1 |
| `transpose(dim1, dim2)` | Swap dimensions | `buf.transpose(0, 1)` - swap dims 0 and 1 |

**Reference Counting:**

Views increment reference counts to keep memory alive:
1. Host memory: `alloc->ref_count++` prevents premature deallocation
2. Device memory: `dev_ref_count->count++` keeps device allocation valid

For device memory views (crops/slices), a special `DeviceRefCountCropped` structure maintains a reference to the original buffer, ensuring device memory remains valid through the view's lifetime.

Sources: [src/runtime/HalideBuffer.h:501-570](), [src/runtime/HalideBuffer.h:304-326]()

## Halide::Buffer High-Level Wrapper

The `Halide::Buffer<T, Dims>` class (defined in [src/Buffer.h]()) extends `Runtime::Buffer` with additional features for compiler integration:

**Architecture**

```mermaid
classDiagram
    class Buffer~T,Dims~ {
        -IntrusivePtr~BufferContents~ contents
        +name() string
        +defined() bool
        +dimensions() int
        +operator()(Expr...) Expr
        +copy_to_device()
        +copy_to_host()
    }
    
    class BufferContents {
        +RefCount ref_count
        +string name
        +Runtime::Buffer~~ buf
    }
    
    class Runtime_Buffer {
        +halide_buffer_t buf
        +AllocationHeader* alloc
        +T& operator()(int...)
    }
    
    Buffer~T,Dims~ --> BufferContents : contains
    BufferContents --> Runtime_Buffer : wraps
```

**Key Differences from Runtime::Buffer:**

1. **Named buffers**: Every `Halide::Buffer` has a name for debugging and code generation
2. **Expression integration**: `operator()` with `Expr` arguments creates `buffer_accessor` IR nodes
3. **Reference semantics**: Uses `IntrusivePtr` for automatic memory management
4. **Type conversions**: Safe conversions between const/non-const and void types

**Type Safety:**

```cpp
Buffer<float> a(100, 100);
Buffer<const float> b(a);    // OK: non-const to const
Buffer<void> c(a);           // OK: to type-erased
Buffer<float> d(c);          // OK: runtime type check
Buffer<int> e(a);            // Error: type mismatch
```

**Usage in Compilation:**

During lowering, the compiler:
1. Identifies `Halide::Buffer` arguments via `infer_arguments()`
2. Converts them to `halide_buffer_t*` parameters in generated code
3. Generates buffer parameter checks via `add_image_checks()`

The `buffer_accessor()` function creates IR expressions for buffer access, which are later lowered to direct memory accesses or device operations.

Sources: [src/Buffer.h:110-180](), [src/Buffer.cpp:1-100](), [src/InferArguments.cpp:1-200]()

## Custom Runtime Handlers

The Halide runtime allows comprehensive customization by replacing default handlers. This is useful for:
- Integrating with application-specific subsystems
- Debugging and instrumentation
- Alternative execution models (e.g., distributed computing)

**Customizable Functions Overview**

```mermaid
flowchart TD
    DefaultRuntime["Default Runtime Implementations"] --> Memory["Memory Management"]
    DefaultRuntime --> Threading["Threading"]
    DefaultRuntime --> IO["I/O and Errors"]
    DefaultRuntime --> Symbol["Symbol Resolution"]
    
    Memory --> halide_default_malloc
    Memory --> halide_default_free
    
    Threading --> halide_default_do_par_for
    Threading --> halide_default_do_parallel_tasks
    Threading --> halide_default_do_task
    
    IO --> halide_default_print
    IO --> halide_default_error
    IO --> halide_default_trace
    
    Symbol --> halide_default_get_symbol
    Symbol --> halide_default_load_library
    
    UserCode["User Code"] -->|"replaces"| CustomHandlers["Custom Handlers"]
    CustomHandlers -.->|"override"| Memory
    CustomHandlers -.->|"override"| Threading
    CustomHandlers -.->|"override"| IO
    CustomHandlers -.->|"override"| Symbol
```

**Setter Functions:**

| Setter | Replaces |
|--------|----------|
| `halide_set_custom_malloc(fn)` | Memory allocation |
| `halide_set_custom_free(fn)` | Memory deallocation |
| `halide_set_custom_do_par_for(fn)` | Parallel for loops |
| `halide_set_custom_do_task(fn)` | Individual task execution |
| `halide_set_custom_do_loop_task(fn)` | Loop task execution |
| `halide_set_custom_do_parallel_tasks(fn)` | Complex parallel tasks |
| `halide_set_custom_print(fn)` | Print messages |
| `halide_set_error_handler(fn)` | Error handling |
| `halide_set_custom_trace(fn)` | Trace events |
| `halide_set_custom_get_symbol(fn)` | Symbol lookup |
| `halide_set_custom_load_library(fn)` | Dynamic library loading |
| `halide_set_custom_get_library_symbol(fn)` | Library symbol lookup |

**Comprehensive Parallel Runtime Customization:**

For complex customization, use `halide_set_custom_parallel_runtime()` to replace all parallel execution functions at once:

```cpp
void halide_set_custom_parallel_runtime(
    halide_do_par_for_t,
    halide_do_task_t,
    halide_do_loop_task_t,
    halide_do_parallel_tasks_t,
    halide_semaphore_init_t,
    halide_semaphore_try_acquire_t,
    halide_semaphore_release_t
);
```

This is particularly useful when implementing custom schedulers or integrating with existing task systems.

Sources: [src/runtime/HalideRuntime.h:351-362](), [src/runtime/HalideRuntime.h:434-461]()

## Common Use Cases

### Image Processing

```cpp
// Grayscale image
Buffer<uint8_t> grayscale(width, height);

// RGB image (interleaved - R,G,B values adjacent in memory)
Buffer<uint8_t> rgb = Buffer<uint8_t>::make_interleaved(width, height, 3);

// Access a specific pixel
uint8_t value = grayscale(x, y);
uint8_t red = rgb(x, y, 0);
```

### Tensor Operations

```cpp
// 4D tensor for deep learning (batch, channels, height, width)
Buffer<float> features(batch_size, num_channels, height, width);

// Cropping a region of interest
Buffer<float> region = features.crop(2, y_start, height_region)
                               .crop(3, x_start, width_region);
```

### Device Acceleration

```cpp
// Allocate on GPU
buffer.device_malloc(DeviceAPI::CUDA);

// Copy to GPU, process, then copy back
buffer.copy_to_device();
// ... run GPU processing ...
buffer.copy_to_host();
```

Sources: [test/correctness/halide_buffer.cpp:106-465]()

## Best Practices

1. **Use static typing when possible** for better compile-time checking and performance
2. **Avoid unnecessary copies** by using crop/slice/embed for creating views
3. **Be aware of memory ownership** when managing device memory
4. **Use for_each_element/for_each_value** for efficient bulk operations
5. **Check dirty flags** before copying between host and device

Sources: [src/runtime/HalideBuffer.h:572-682]()

---

# Page: Device Interface Abstraction

# Device Interface Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/runtime/cl_functions.h](src/runtime/cl_functions.h)
- [src/runtime/cuda.cpp](src/runtime/cuda.cpp)
- [src/runtime/cuda_functions.h](src/runtime/cuda_functions.h)
- [src/runtime/device_interface.cpp](src/runtime/device_interface.cpp)
- [src/runtime/device_interface.h](src/runtime/device_interface.h)
- [src/runtime/metal.cpp](src/runtime/metal.cpp)
- [src/runtime/mini_cl.h](src/runtime/mini_cl.h)
- [src/runtime/mini_cuda.h](src/runtime/mini_cuda.h)
- [src/runtime/opencl.cpp](src/runtime/opencl.cpp)

</details>



## Purpose and Scope

The Device Interface Abstraction provides a uniform API for managing device memory and operations across multiple GPU and accelerator backends (OpenCL, CUDA, Metal, Vulkan, WebGPU, etc.). This abstraction allows Halide code to work with device memory without knowing the specific backend implementation details.

This page covers the generic device interface mechanism and its implementation contract. For information about specific runtime implementations (context management, kernel compilation), see [GPU Runtime Implementations](#7.3). For the user-facing buffer API, see [Buffer Management API](#3.4). For the core buffer structure, see [Core Runtime and Buffer API](#7.1).

---

## Architecture Overview

The device interface uses a two-level indirection pattern to separate the stable public API from backend-specific implementations:

```mermaid
graph TB
    subgraph "User Code"
        APP["Application Code"]
        HBUF["halide_buffer_t<br/>device: uint64_t<br/>device_interface: *"]
    end
    
    subgraph "Public API Layer"
        API_MALLOC["halide_device_malloc()"]
        API_FREE["halide_device_free()"]
        API_COPY_H["halide_copy_to_host()"]
        API_COPY_D["halide_copy_to_device()"]
        API_SYNC["halide_device_sync()"]
        API_WRAP["halide_device_wrap_native()"]
    end
    
    subgraph "Interface Abstraction"
        IFACE["halide_device_interface_t<br/>impl: *halide_device_interface_impl_t"]
        IMPL["halide_device_interface_impl_t<br/>function pointer table"]
    end
    
    subgraph "Backend Implementations"
        OCL_IMPL["OpenCL Implementation<br/>opencl_device_interface"]
        CUDA_IMPL["CUDA Implementation<br/>cuda_device_interface"]
        MTL_IMPL["Metal Implementation<br/>metal_device_interface"]
    end
    
    APP --> HBUF
    APP --> API_MALLOC
    APP --> API_COPY_H
    
    HBUF --> IFACE
    
    API_MALLOC --> IMPL
    API_FREE --> IMPL
    API_COPY_H --> IMPL
    API_COPY_D --> IMPL
    API_SYNC --> IMPL
    API_WRAP --> IMPL
    
    IFACE --> IMPL
    
    IMPL -.implements.-> OCL_IMPL
    IMPL -.implements.-> CUDA_IMPL
    IMPL -.implements.-> MTL_IMPL
```

**Sources:** [src/runtime/device_interface.h:1-55](), [src/runtime/device_interface.cpp:1-600]()

---

## The halide_device_interface_impl_t Structure

The core of the abstraction is `halide_device_interface_impl_t`, a structure containing function pointers for all device operations:

### Function Pointer Table

```mermaid
graph LR
    subgraph "halide_device_interface_impl_t"
        USE["use_module()"]
        REL["release_module()"]
        MALLOC["device_malloc()"]
        FREE["device_free()"]
        SYNC["device_sync()"]
        RELEASE["device_release()"]
        COPY_H["copy_to_host()"]
        COPY_D["copy_to_device()"]
        DH_MALLOC["device_and_host_malloc()"]
        DH_FREE["device_and_host_free()"]
        BUF_COPY["buffer_copy()"]
        CROP["device_crop()"]
        SLICE["device_slice()"]
        REL_CROP["device_release_crop()"]
        WRAP["wrap_native()"]
        DETACH["detach_native()"]
    end
    
    USE --> |"Reference counting"| REL
    MALLOC --> |"Allocates"| FREE
    COPY_H --> |"Coherency"| COPY_D
    DH_MALLOC --> |"Zero-copy"| DH_FREE
    WRAP --> |"Interop"| DETACH
```

**Sources:** [src/runtime/device_interface.h:8-37]()

### Member Functions

| Function Pointer | Purpose | Default Implementation |
|-----------------|---------|----------------------|
| `use_module()` | Increment reference count for runtime module | `halide_use_jit_module` (JIT) or no-op (AOT) |
| `release_module()` | Decrement reference count for runtime module | `halide_release_jit_module` (JIT) or no-op (AOT) |
| `device_malloc()` | Allocate device memory | Backend-specific |
| `device_free()` | Free device memory | Backend-specific |
| `device_sync()` | Wait for device operations to complete | Backend-specific |
| `device_release()` | Release all device resources | Backend-specific |
| `copy_to_host()` | Copy data from device to host | Backend-specific |
| `copy_to_device()` | Copy data from host to device | Backend-specific |
| `device_and_host_malloc()` | Allocate both host and device memory | `halide_default_device_and_host_malloc` |
| `device_and_host_free()` | Free both host and device memory | `halide_default_device_and_host_free` |
| `buffer_copy()` | Copy between buffers (possibly cross-device) | `halide_default_buffer_copy` |
| `device_crop()` | Create cropped view of device buffer | `halide_default_device_crop` |
| `device_slice()` | Create sliced view of device buffer | `halide_default_device_slice` |
| `device_release_crop()` | Release cropped/sliced view | `halide_default_device_release_crop` |
| `wrap_native()` | Wrap external device pointer | `halide_default_device_wrap_native` |
| `detach_native()` | Detach external device pointer | `halide_default_device_detach_native` |

**Sources:** [src/runtime/device_interface.h:8-37]()

---

## Buffer Device Association

The `halide_buffer_t` structure maintains the connection between host and device memory:

```mermaid
graph TB
    subgraph "halide_buffer_t"
        HOST["host: uint8_t*<br/>Host memory pointer"]
        DEVICE["device: uint64_t<br/>Device handle (opaque)"]
        IFACE_PTR["device_interface:<br/>*halide_device_interface_t"]
        FLAGS["flags:<br/>host_dirty | device_dirty"]
    end
    
    subgraph "Device Handle Interpretation"
        CUDA_PTR["CUDA: CUdeviceptr"]
        OCL_HANDLE["OpenCL: device_handle{<br/>cl_mem, offset}"]
        MTL_HANDLE["Metal: device_handle{<br/>mtl_buffer*, offset}"]
    end
    
    DEVICE -.for CUDA.-> CUDA_PTR
    DEVICE -.for OpenCL.-> OCL_HANDLE
    DEVICE -.for Metal.-> MTL_HANDLE
    
    IFACE_PTR --> |"points to"| IMPL_TABLE["Backend's<br/>device_interface_impl_t"]
```

### Dirty Bit Protocol

The `flags` field tracks memory coherency state:

| Host Dirty | Device Dirty | State | Required Action |
|-----------|--------------|-------|----------------|
| false | false | Clean | No copy needed |
| true | false | Host modified | Copy to device before kernel launch |
| false | true | Device modified | Copy to host before CPU access |
| true | true | **INVALID** | Error condition |

**Sources:** [src/runtime/device_interface.cpp:30-54](), [src/runtime/device_interface.cpp:154-205]()

---

## Memory Management Operations

### Basic Allocation

```mermaid
sequenceDiagram
    participant User
    participant API as halide_device_malloc
    participant Impl as device_interface->impl
    participant Backend as CUDA/OpenCL/Metal

    User->>API: halide_device_malloc(buf, interface)
    API->>API: Validate buffer
    API->>Impl: use_module()
    API->>Backend: device_malloc(buf)
    Backend->>Backend: Allocate device memory
    Backend->>Backend: Set buf->device
    Backend->>Backend: Set buf->device_interface
    Backend-->>API: Return success
    API-->>User: Return success
```

**Key Implementation Details:**

- `halide_device_malloc` wrapper calls `device_interface->impl->device_malloc`
- Backend allocates memory and stores handle in `buf->device`
- Backend sets `buf->device_interface` to its own interface
- Reference counting via `use_module()` prevents premature unloading

**Sources:** [src/runtime/device_interface.cpp:251-271]()

### Zero-Copy Allocation

For unified memory architectures, `device_and_host_malloc` can allocate shared memory:

```mermaid
graph TD
    START["halide_device_and_host_malloc()"]
    CHECK{"Backend has<br/>custom impl?"}
    DEFAULT["halide_default_device_and_host_malloc()"]
    CUSTOM["Backend-specific implementation"]
    H_MALLOC["halide_malloc() for host"]
    D_MALLOC["device_malloc() for device"]
    UNIFIED["Allocate unified/shared memory"]
    
    START --> CHECK
    CHECK -->|No| DEFAULT
    CHECK -->|Yes| CUSTOM
    DEFAULT --> H_MALLOC
    H_MALLOC --> D_MALLOC
    CUSTOM --> UNIFIED
```

Default implementation allocates separately:
```
halide_default_device_and_host_malloc:
  1. Allocate host memory via halide_malloc()
  2. Call device_malloc() for device memory
  3. Both buf->host and buf->device are set
```

**Sources:** [src/runtime/device_interface.cpp:302-323](), [src/runtime/device_interface.cpp:348-365]()

---

## Data Transfer and Synchronization

### Copy Operations

The device interface manages bidirectional data transfer with dirty bit tracking:

```mermaid
graph TB
    subgraph "halide_copy_to_host()"
        CTH_START["Check device_dirty"]
        CTH_DIRTY{"device_dirty?"}
        CTH_SKIP["Skip (no-op)"]
        CTH_LOCK["Acquire device_copy_mutex"]
        CTH_CALL["impl->copy_to_host()"]
        CTH_CLEAR["Clear device_dirty"]
        
        CTH_START --> CTH_DIRTY
        CTH_DIRTY -->|false| CTH_SKIP
        CTH_DIRTY -->|true| CTH_LOCK
        CTH_LOCK --> CTH_CALL
        CTH_CALL --> CTH_CLEAR
    end
    
    subgraph "halide_copy_to_device()"
        CTD_START["Check host_dirty"]
        CTD_DIRTY{"host_dirty?"}
        CTD_SKIP["Skip (no-op)"]
        CTD_ENSURE["Ensure device allocated"]
        CTD_CALL["impl->copy_to_device()"]
        CTD_CLEAR["Clear host_dirty"]
        
        CTD_START --> CTD_DIRTY
        CTD_DIRTY -->|false| CTD_SKIP
        CTD_DIRTY -->|true| CTD_ENSURE
        CTD_ENSURE --> CTD_CALL
        CTD_CALL --> CTD_CLEAR
    end
```

**Thread Safety:** Both functions use `device_copy_mutex` for mutual exclusion.

**Sources:** [src/runtime/device_interface.cpp:141-150](), [src/runtime/device_interface.cpp:154-212]()

### Synchronization

```
halide_device_sync(buf):
  1. Validate buffer has device interface
  2. Call impl->device_sync(buf)
  3. Backend blocks until device operations complete
```

For global synchronization without a specific buffer:
```
halide_device_sync_global(device_interface):
  1. Call impl->device_sync(nullptr)
  2. Backend performs context-wide sync
```

**Sources:** [src/runtime/device_interface.cpp:216-232](), [src/runtime/device_interface.cpp:240-248]()

---

## Buffer Copy Between Devices

The `buffer_copy` operation handles complex cross-device scenarios:

```mermaid
graph TD
    START["halide_buffer_copy(src, dst_interface, dst)"]
    LOCK["Acquire device_copy_mutex"]
    CHECK_IFACE{"dst has<br/>device_interface?"}
    ALLOC["device_malloc(dst)"]
    SAME_IFACE{"src & dst same<br/>interface?"}
    D2D["Direct device-to-device"]
    D2H["Copy src to host"]
    H2D["Copy host to dst"]
    
    START --> LOCK
    LOCK --> CHECK_IFACE
    CHECK_IFACE -->|No| ALLOC
    CHECK_IFACE -->|Yes| SAME_IFACE
    ALLOC --> SAME_IFACE
    SAME_IFACE -->|Yes| D2D
    SAME_IFACE -->|No| D2H
    D2H --> H2D
```

**Decision Flow:**

1. **Same device interface:** Call `impl->buffer_copy()` for direct device-to-device copy
2. **Different interfaces:** Route through host memory:
   - Call `copy_to_host` on source
   - Call `copy_to_device` on destination
3. **Device dirty management:** Properly track which buffer holds modified data

**Sources:** [src/runtime/device_interface.cpp:483-600]()

---

## Reference Counting and Module Lifecycle

### Module Management

Each device interface implementation uses reference counting to manage runtime module lifetime:

```mermaid
stateDiagram-v2
    [*] --> Unloaded
    Unloaded --> Loaded: use_module()
    Loaded --> Loaded: use_module() (count++)
    Loaded --> Loaded: release_module() (count--)
    Loaded --> Unloaded: release_module() (count==0)
    Unloaded --> [*]
```

**Implementation:**

```
In JIT mode:
- use_module() → halide_use_jit_module()
- release_module() → halide_release_jit_module()

In AOT mode:
- use_module() → no-op (linked statically)
- release_module() → no-op
```

### Use Module Wrapper

The `call_device_interface` helper automatically manages reference counting:

```
template<typename Fn, typename... Args>
call_device_interface(device_interface, fn, args...):
  UseModule guard(device_interface)  // Calls use_module()
  result = fn(args...)
  return result
  // Destructor calls release_module()
```

**Sources:** [src/runtime/device_interface.cpp:62-86]()

---

## Backend Implementations

### OpenCL Implementation

```mermaid
graph TB
    subgraph "OpenCL Device Interface"
        OCL_IFACE["opencl_device_interface"]
        OCL_IMPL["opencl_device_interface_impl_t"]
    end
    
    subgraph "Context Management"
        CTX["ClContext RAII wrapper"]
        ACQUIRE["halide_acquire_cl_context()"]
        RELEASE["halide_release_cl_context()"]
        LOCK["thread_lock (spinlock)"]
    end
    
    subgraph "Device Handle"
        HANDLE["device_handle struct<br/>{cl_mem mem, uint64_t offset}"]
    end
    
    subgraph "OpenCL Operations"
        CREATE_BUF["clCreateBuffer()"]
        RELEASE_BUF["clReleaseMemObject()"]
        ENQUEUE_READ["clEnqueueReadBuffer()"]
        ENQUEUE_WRITE["clEnqueueWriteBuffer()"]
        ENQUEUE_COPY["clEnqueueCopyBuffer()"]
        FINISH["clFinish()"]
    end
    
    OCL_IFACE --> OCL_IMPL
    OCL_IMPL --> CTX
    CTX --> ACQUIRE
    CTX --> RELEASE
    ACQUIRE --> LOCK
    
    OCL_IMPL --> HANDLE
    HANDLE --> CREATE_BUF
    HANDLE --> RELEASE_BUF
    HANDLE --> ENQUEUE_READ
    HANDLE --> ENQUEUE_WRITE
    HANDLE --> ENQUEUE_COPY
    
    OCL_IMPL --> FINISH
```

**Key Implementation Points:**

- **Device Handle:** OpenCL uses a struct with `cl_mem` and `offset` to support sub-buffers
- **Context Acquisition:** Uses `ClContext` RAII wrapper with spinlock protection
- **Copy Operations:** Maps to `clEnqueueReadBuffer`, `clEnqueueWriteBuffer`, `clEnqueueCopyBuffer`
- **Synchronization:** `device_sync` calls `clFinish()` on command queue

**Sources:** [src/runtime/opencl.cpp:264-310](), [src/runtime/opencl.cpp:315-322](), [src/runtime/opencl.cpp:667-713](), [src/runtime/opencl.cpp:870-934]()

### CUDA Implementation

```mermaid
graph TB
    subgraph "CUDA Device Interface"
        CUDA_IFACE["cuda_device_interface"]
        CUDA_IMPL["cuda_device_interface_impl_t"]
    end
    
    subgraph "Context Management"
        CU_CTX["Context RAII wrapper"]
        ACQUIRE["halide_cuda_acquire_context()"]
        RELEASE["halide_cuda_release_context()"]
        PUSH["cuCtxPushCurrent()"]
        POP["cuCtxPopCurrent()"]
    end
    
    subgraph "Device Handle"
        CU_PTR["CUdeviceptr<br/>(directly in buf->device)"]
    end
    
    subgraph "CUDA Operations"
        MEM_ALLOC["cuMemAlloc()"]
        MEM_FREE["cuMemFree()"]
        H2D["cuMemcpyHtoD()"]
        D2H["cuMemcpyDtoH()"]
        D2D["cuMemcpyDtoD()"]
        SYNC["cuCtxSynchronize()"]
    end
    
    subgraph "Allocation Caching"
        FREE_LIST["free_list<br/>Cached allocations"]
        QUANTIZE["quantize_allocation_size()"]
    end
    
    CUDA_IFACE --> CUDA_IMPL
    CUDA_IMPL --> CU_CTX
    CU_CTX --> ACQUIRE
    CU_CTX --> PUSH
    CU_CTX --> POP
    CU_CTX --> RELEASE
    
    CUDA_IMPL --> CU_PTR
    CU_PTR --> MEM_ALLOC
    CU_PTR --> MEM_FREE
    CU_PTR --> H2D
    CU_PTR --> D2H
    CU_PTR --> D2D
    
    CUDA_IMPL --> FREE_LIST
    FREE_LIST --> QUANTIZE
    MEM_FREE -.cache.-> FREE_LIST
    MEM_ALLOC -.reuse.-> FREE_LIST
```

**Key Implementation Points:**

- **Device Handle:** CUDA stores `CUdeviceptr` directly in `buf->device` (no wrapper struct)
- **Context Stack:** Uses `cuCtxPushCurrent`/`cuCtxPopCurrent` for thread-local context
- **Allocation Caching:** Maintains free list for faster allocation reuse with quantization
- **Stream Support:** Can use custom streams via `halide_cuda_get_stream()`

**Sources:** [src/runtime/cuda.cpp:266-316](), [src/runtime/cuda.cpp:509-524](), [src/runtime/cuda.cpp:639-713](), [src/runtime/cuda.cpp:770-869]()

### Metal Implementation

```mermaid
graph TB
    subgraph "Metal Device Interface"
        MTL_IFACE["metal_device_interface"]
        MTL_IMPL["metal_device_interface_impl_t"]
    end
    
    subgraph "Context Management"
        MTL_CTX["MetalContextHolder"]
        ACQUIRE["halide_metal_acquire_context()"]
        RELEASE["halide_metal_release_context()"]
        MUTEX["thread_lock (mutex)"]
        POOL["Autorelease pool"]
    end
    
    subgraph "Device Handle"
        MTL_HANDLE["device_handle struct<br/>{mtl_buffer* buf, uint64_t offset}"]
    end
    
    subgraph "Metal Objects"
        DEVICE["mtl_device"]
        QUEUE["mtl_command_queue"]
        CMD_BUF["mtl_command_buffer"]
        BLIT["mtl_blit_command_encoder"]
    end
    
    subgraph "Objective-C Bridge"
        OBJC["objc_msgSend wrappers"]
        NEW_BUF["new_buffer()"]
        NEW_QUEUE["new_command_queue()"]
        BUF_COPY["buffer_to_buffer_1d_copy()"]
    end
    
    MTL_IFACE --> MTL_IMPL
    MTL_IMPL --> MTL_CTX
    MTL_CTX --> ACQUIRE
    MTL_CTX --> POOL
    MTL_CTX --> RELEASE
    ACQUIRE --> MUTEX
    
    MTL_IMPL --> MTL_HANDLE
    MTL_HANDLE --> NEW_BUF
    
    MTL_CTX --> DEVICE
    MTL_CTX --> QUEUE
    DEVICE --> NEW_BUF
    QUEUE --> CMD_BUF
    CMD_BUF --> BLIT
    BLIT --> BUF_COPY
    
    NEW_BUF --> OBJC
    NEW_QUEUE --> OBJC
    BUF_COPY --> OBJC
```

**Key Implementation Points:**

- **Device Handle:** Metal uses struct with `mtl_buffer*` and `offset` for buffer views
- **Objective-C Interop:** All Metal API calls go through `objc_msgSend` wrappers
- **Command Buffers:** Operations are encoded and committed asynchronously
- **Memory Model:** Supports managed buffers requiring explicit synchronization
- **Error Handling:** Uses completion handlers to capture async errors

**Sources:** [src/runtime/metal.cpp:420-499](), [src/runtime/metal.cpp:316-320](), [src/runtime/metal.cpp:37-42]()

---

## Error Handling and Validation

### Buffer Validation

All device operations perform comprehensive validation:

```
debug_log_and_validate_buf(buf, routine_name):
  1. Check buf != nullptr
  2. Verify device_interface set ⟺ device set
  3. Ensure not both host_dirty and device_dirty
  4. Log buffer state for debugging
```

**Common Error Codes:**

| Error Code | Condition | Recovery |
|-----------|-----------|----------|
| `halide_error_buffer_is_null` | Buffer pointer is null | Fix caller |
| `halide_error_no_device_interface` | Device set but no interface | Internal error |
| `halide_error_device_interface_no_device` | Interface set but no device | Internal error |
| `halide_error_host_and_device_dirty` | Both dirty flags set | Invalid state |
| `halide_error_incompatible_device_interface` | Switching interfaces not allowed | Use explicit copy |

**Sources:** [src/runtime/device_interface.cpp:87-127]()

### Operation Error Handling

```mermaid
graph TD
    START["Device Operation"]
    VALIDATE["Validate buffer state"]
    ACQUIRE["Acquire mutex/lock"]
    CHECK_INTERFACE{"Interface<br/>available?"}
    CALL["Call impl function"]
    RELEASE["Release mutex/lock"]
    ERROR["Return error code"]
    SUCCESS["Return success"]
    
    START --> VALIDATE
    VALIDATE -->|Invalid| ERROR
    VALIDATE -->|Valid| ACQUIRE
    ACQUIRE --> CHECK_INTERFACE
    CHECK_INTERFACE -->|No| ERROR
    CHECK_INTERFACE -->|Yes| CALL
    CALL -->|Error| ERROR
    CALL -->|Success| RELEASE
    RELEASE --> SUCCESS
```

**Error Propagation:**

Device operations return `int` error codes (never throw exceptions):
- `halide_error_code_success` (0) on success
- Negative values for various error conditions
- Errors are logged via the `error()` function
- Callers must check return values

**Sources:** [src/runtime/device_interface.cpp:141-289]()

---

## Native Pointer Wrapping

The device interface supports wrapping externally-allocated device memory:

### Wrap/Detach Protocol

```mermaid
sequenceDiagram
    participant App
    participant WrapAPI as halide_device_wrap_native
    participant Impl as device_interface->impl
    participant Backend

    App->>App: Allocate device memory externally
    App->>WrapAPI: wrap_native(buf, handle, interface)
    WrapAPI->>Impl: use_module()
    WrapAPI->>Backend: wrap_native(buf, handle)
    Backend->>Backend: Set buf->device = handle
    Backend-->>WrapAPI: Success
    WrapAPI-->>App: Success
    
    Note over App: Use buffer normally
    
    App->>App: halide_device_detach_native(buf)
    Note over App,Backend: Detach without freeing device memory
    App->>App: Free device memory externally
```

**Use Cases:**

1. **Interoperability:** Integrate Halide with external GPU frameworks
2. **Pre-allocated Memory:** Use memory pools or memory-mapped buffers
3. **Zero-Copy Paths:** Share memory between different GPU libraries

**Sources:** [src/runtime/device_interface.cpp:383-420](), [src/runtime/device_interface.cpp:422-452]()

### Default Implementation

```
halide_default_device_wrap_native(buf, handle):
  if buf->device != 0:
    return error (already has device memory)
  buf->device_interface->impl->use_module()
  buf->device = handle
  return success

halide_default_device_detach_native(buf):
  if buf->device == 0:
    return success (no-op)
  buf->device_interface->impl->release_module()
  buf->device = 0
  buf->device_interface = nullptr
  return success
```

**Note:** `detach_native` does NOT free the device memory—that's the caller's responsibility.

**Sources:** [src/runtime/device_interface.cpp:422-452]()

---

## Summary

The Device Interface Abstraction provides:

1. **Uniform API:** Single set of functions works across all backends
2. **Runtime Polymorphism:** Function pointer dispatch to backend implementations
3. **Memory Coherency:** Dirty bit protocol tracks host/device synchronization
4. **Reference Counting:** Prevents premature unloading of runtime modules
5. **Thread Safety:** Mutex protection for copy operations
6. **Extensibility:** Easy to add new backends by implementing the interface

**Key Files:**
- [src/runtime/device_interface.h:1-55]() - Interface definition
- [src/runtime/device_interface.cpp:1-600]() - Generic implementation
- [src/runtime/opencl.cpp]() - OpenCL backend
- [src/runtime/cuda.cpp]() - CUDA backend
- [src/runtime/metal.cpp]() - Metal backend

---

# Page: GPU Runtime Implementations

# GPU Runtime Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/runtime/cl_functions.h](src/runtime/cl_functions.h)
- [src/runtime/cuda.cpp](src/runtime/cuda.cpp)
- [src/runtime/cuda_functions.h](src/runtime/cuda_functions.h)
- [src/runtime/device_interface.cpp](src/runtime/device_interface.cpp)
- [src/runtime/device_interface.h](src/runtime/device_interface.h)
- [src/runtime/metal.cpp](src/runtime/metal.cpp)
- [src/runtime/mini_cl.h](src/runtime/mini_cl.h)
- [src/runtime/mini_cuda.h](src/runtime/mini_cuda.h)
- [src/runtime/opencl.cpp](src/runtime/opencl.cpp)

</details>



This page documents Halide's GPU runtime implementations, which provide the low-level infrastructure for executing GPU code. The runtime handles dynamic library loading, context management, device memory allocation, kernel compilation at runtime, and buffer transfers between host and device.

## Runtime Architecture Overview

Each GPU backend implements the `halide_device_interface_t` interface, providing a consistent API for device operations across different GPU platforms. The runtime dynamically loads vendor-specific libraries and manages GPU resources.

**Runtime Architecture and Dynamic Loading**

```mermaid
flowchart TD
    subgraph "Generated Code"
        Pipeline["Generated Pipeline"] --> DeviceInterface["halide_device_interface_t*"]
    end

    subgraph "Device Interface Layer"
        DeviceInterface --> ImplStruct["halide_device_interface_impl_t"]
        ImplStruct --> Ops["device_malloc\ndevice_free\ncopy_to_host\ncopy_to_device\ndevice_sync"]
    end

    subgraph "Runtime Implementations"
        Ops --> CUDAImpl["cuda.cpp"]
        Ops --> OpenCLImpl["opencl.cpp"]
        Ops --> MetalImpl["metal.cpp"]
        Ops --> VulkanImpl["vulkan.cpp"]
        Ops --> WebGPUImpl["webgpu.cpp"]
    end

    subgraph "Dynamic Library Loading"
        CUDAImpl --> LoadCUDA["halide_cuda_get_symbol\nload_libcuda"]
        OpenCLImpl --> LoadOpenCL["halide_opencl_get_symbol\nload_libopencl"]
        MetalImpl --> LoadMetal["Metal.framework\n(static link)"]
        
        LoadCUDA --> LibCUDA["libcuda.so\nnvcuda.dll"]
        LoadOpenCL --> LibOpenCL["libOpenCL.so\nopencl.dll"]
    end

    subgraph "Vendor Drivers"
        LibCUDA --> NVIDIADriver["NVIDIA Driver"]
        LibOpenCL --> OCLDriver["OpenCL ICD"]
        LoadMetal --> AppleDriver["Apple Metal Driver"]
    end
```

Sources: [src/runtime/device_interface.h:8-37](), [src/runtime/cuda.cpp:28-61](), [src/runtime/opencl.cpp:24-53](), [src/runtime/metal.cpp:1-36]()

## Device Interface Structure

The `halide_device_interface_t` and `halide_device_interface_impl_t` structures define the common interface that all GPU runtimes implement. This abstraction allows generated code to work with any GPU backend through function pointers.

**Device Interface Structure**

```mermaid
classDiagram
    class halide_device_interface_t {
        +halide_device_interface_impl_t* impl
        +device_malloc(void*, halide_buffer_t*)
        +device_free(void*, halide_buffer_t*)
        +device_sync(void*, halide_buffer_t*)
        +copy_to_host(void*, halide_buffer_t*)
        +copy_to_device(void*, halide_buffer_t*)
    }

    class halide_device_interface_impl_t {
        +void (*use_module)()
        +void (*release_module)()
        +int (*device_malloc)(...)
        +int (*device_free)(...)
        +int (*device_sync)(...)
        +int (*copy_to_host)(...)
        +int (*copy_to_device)(...)
        +int (*device_and_host_malloc)(...)
        +int (*buffer_copy)(...)
        +int (*wrap_native)(...)
        +int (*detach_native)(...)
    }

    class cuda_device_interface {
        <<global>>
        +impl = &cuda_device_interface_impl
    }

    class opencl_device_interface {
        <<global>>
        +impl = &opencl_device_interface_impl
    }

    class metal_device_interface {
        <<global>>
        +impl = &metal_device_interface_impl
    }

    halide_device_interface_t --> halide_device_interface_impl_t
    cuda_device_interface --|> halide_device_interface_t
    opencl_device_interface --|> halide_device_interface_t
    metal_device_interface --|> halide_device_interface_t
```

Sources: [src/runtime/device_interface.h:8-37](), [src/runtime/cuda.cpp:104](), [src/runtime/opencl.cpp:82-83](), [src/runtime/metal.cpp:310]()

## Supported GPU Runtimes

Halide implements runtime support for the following GPU APIs:

| Runtime | API | Library Loading | Context Type | Kernel Format | Primary Platform |
|---------|-----|-----------------|--------------|---------------|------------------|
| CUDA | CUDA Driver API | Dynamic (libcuda.so/nvcuda.dll) | `CUcontext` | PTX strings | NVIDIA GPUs |
| OpenCL | OpenCL 1.1+ | Dynamic (libOpenCL.so/opencl.dll) | `cl_context` + `cl_command_queue` | OpenCL C strings | Cross-platform |
| Metal | Metal | Static link (Metal.framework) | `id<MTLDevice>` + `id<MTLCommandQueue>` | Metal source/binary | Apple GPUs |
| Vulkan | Vulkan | Dynamic | `VkDevice` + `VkQueue` | SPIR-V binary | Cross-platform |
| WebGPU | WebGPU | Static/dynamic | `WGPUDevice` + `WGPUQueue` | WGSL strings | Web/native |

Sources: [src/runtime/cuda.cpp:28-61](), [src/runtime/opencl.cpp:24-53](), [src/runtime/metal.cpp:1-36]()

## Dynamic Library Loading

GPU runtimes dynamically load vendor libraries at initialization to avoid hard dependencies. Each runtime implements a `get_symbol` function to resolve API functions from shared libraries.

**Library Loading Sequence**

```mermaid
flowchart TD
    FirstUse["First GPU operation"] --> CheckLoaded{"Library\nalready loaded?"}
    CheckLoaded -->|No| TryLoad["Try library names"]
    CheckLoaded -->|Yes| UseExisting["Use cached handle"]
    
    TryLoad --> CUDANames["CUDA:\nlibcuda.so\nnvcuda.dll\nlibcuda.dylib"]
    TryLoad --> OpenCLNames["OpenCL:\nlibOpenCL.so\nopencl.dll\nOpenCL.framework"]
    
    CUDANames --> LoadLib["halide_load_library"]
    OpenCLNames --> LoadLib
    
    LoadLib --> Success{"Success?"}
    Success -->|Yes| CacheHandle["Cache lib handle"]
    Success -->|No| TryNext["Try next name"]
    TryNext --> LoadLib
    
    CacheHandle --> LoadSymbols["Load function pointers"]
    LoadSymbols --> CUDAFuncs["CUDA:\ncuInit, cuDeviceGet\ncuCtxCreate, cuMemAlloc\ncuModuleLoadDataEx"]
    LoadSymbols --> OpenCLFuncs["OpenCL:\nclGetPlatformIDs\nclCreateContext\nclCreateBuffer\nclBuildProgram"]
    
    CUDAFuncs --> Ready["Runtime ready"]
    OpenCLFuncs --> Ready
    UseExisting --> Ready
```

Sources: [src/runtime/cuda.cpp:34-61](), [src/runtime/cuda.cpp:74-91](), [src/runtime/opencl.cpp:28-53](), [src/runtime/opencl.cpp:66-80]()

## Context Management

Each runtime manages GPU contexts differently based on the underlying API. Contexts are acquired and released using `halide_<api>_acquire_context` and `halide_<api>_release_context` functions.

### CUDA Context Management

CUDA uses a global `CUcontext` that is created lazily and protected by a mutex. Custom context handlers can be registered using `halide_set_cuda_acquire_context`.

**CUDA Context Acquisition Flow**

```mermaid
flowchart TD
    AcquireContext["halide_cuda_acquire_context"] --> CheckContext{"Global context\nexists?"}
    CheckContext -->|No| LockMutex["Lock context_lock mutex"]
    CheckContext -->|Yes| PushContext["cuCtxPushCurrent(context)"]
    
    LockMutex --> DoubleCheck{"Check again\n(double-checked locking)"}
    DoubleCheck -->|Still null| CreateContext["create_cuda_context"]
    DoubleCheck -->|Created by other thread| UseContext["Use existing"]
    
    CreateContext --> InitCUDA["cuInit(0)"]
    InitCUDA --> GetDevice["cuDeviceGet\n(select device)"]
    GetDevice --> CreateCtx["cuCtxCreate"]
    CreateCtx --> StoreGlobal["Store in global context"]
    
    StoreGlobal --> UnlockMutex["Unlock mutex"]
    UnlockMutex --> PushContext
    UseContext --> UnlockMutex
    
    PushContext --> Return["Return context"]
```

Sources: [src/runtime/cuda.cpp:152-193](), [src/runtime/cuda.cpp:320-501]()

### OpenCL Context Management

OpenCL manages a global `cl_context` and `cl_command_queue` protected by a spin lock. Platform and device selection can be controlled via environment variables.

**OpenCL Context Creation**

```mermaid
flowchart TD
    AcquireContext["halide_acquire_cl_context"] --> SpinLock["Acquire thread_lock\n(spin lock)"]
    SpinLock --> CheckContext{"context == nullptr?"}
    CheckContext -->|Yes| GetPlatforms["clGetPlatformIDs"]
    CheckContext -->|No| ReturnExisting["Return existing"]
    
    GetPlatforms --> SelectPlatform["Select platform\n(HL_OCL_PLATFORM_NAME)"]
    SelectPlatform --> GetDevices["clGetDeviceIDs\n(by device type)"]
    GetDevices --> SelectDevice["Select device\n(halide_get_gpu_device)"]
    
    SelectDevice --> CreateCtx["clCreateContext"]
    CreateCtx --> CreateQueue["clCreateCommandQueue"]
    CreateQueue --> StoreGlobal["Store context + queue"]
    
    StoreGlobal --> ReturnExisting
    ReturnExisting --> ReleaseLock["Release thread_lock"]
```

Sources: [src/runtime/opencl.cpp:225-254](), [src/runtime/opencl.cpp:361-570]()

### Metal Context Management

Metal uses a global `MTLDevice` and `MTLCommandQueue` protected by a mutex. The device is obtained using `MTLCreateSystemDefaultDevice()` or `MTLCopyAllDevices()`.

Sources: [src/runtime/metal.cpp:366-409](), [src/runtime/metal.cpp:291-308]()

## Kernel Compilation and Caching

GPU runtimes compile kernels at first use and cache them for subsequent executions. Each runtime uses a `GPUCompilationCache` template to manage compiled modules.

**Kernel Compilation and Caching**

```mermaid
flowchart TD
    InitKernels["halide_xxx_initialize_kernels\n(called once per pipeline)"] --> CheckCache{"Kernel in\ncompilation_cache?"}
    
    CheckCache -->|Yes| IncRef["Increment reference count"]
    CheckCache -->|No| Compile["Compile kernel"]
    
    Compile --> CUDACompile["CUDA:\ncuModuleLoadDataEx(ptx_src)"]
    Compile --> OpenCLCompile["OpenCL:\nclCreateProgramWithSource\nclBuildProgram"]
    Compile --> MetalCompile["Metal:\nnew_library_with_source\nor new_library_from_data"]
    
    CUDACompile --> StoreCache["Store in compilation_cache"]
    OpenCLCompile --> StoreCache
    MetalCompile --> StoreCache
    
    StoreCache --> IncRef
    IncRef --> StoreState["Store in state_ptr"]
    
    StoreState --> RunKernel["Kernel execution\n(halide_xxx_run)"]
    RunKernel --> FinalizeKernels["halide_xxx_finalize_kernels\n(decrement ref count)"]
    
    FinalizeKernels --> CheckRefs{"Reference\ncount == 0?"}
    CheckRefs -->|Yes| ReleaseModule["Release compiled module"]
    CheckRefs -->|No| KeepCached["Keep in cache"]
```

Sources: [src/runtime/cuda.cpp:318](), [src/runtime/cuda.cpp:559-587](), [src/runtime/opencl.cpp:323](), [src/runtime/opencl.cpp:760-789](), [src/runtime/metal.cpp:321]()

### CUDA Kernel Compilation

CUDA kernels are PTX strings compiled using `cuModuleLoadDataEx`. Compilation options like `CU_JIT_MAX_REGISTERS` can be controlled via environment variables.

```cpp
// CUDA kernel compilation with JIT options
CUjit_option options[] = {CU_JIT_MAX_REGISTERS};
unsigned int max_regs_per_thread = 64;
char *regs = getenv("HL_CUDA_JIT_MAX_REGISTERS");
if (regs) {
    max_regs_per_thread = atoi(regs);
}
void *optionValues[] = {(void *)(uintptr_t)max_regs_per_thread};
CUmodule loaded_module;
CUresult err = cuModuleLoadDataEx(&loaded_module, ptx_src, 1, options, optionValues);
```

Sources: [src/runtime/cuda.cpp:526-551]()

### OpenCL Kernel Compilation

OpenCL kernels are source strings compiled using `clBuildProgram`. Build options can include device capabilities like `MAX_CONSTANT_BUFFER_SIZE`.

Sources: [src/runtime/opencl.cpp:572-658]()

### Metal Kernel Compilation

Metal supports both source compilation (`new_library_with_source`) and pre-compiled binary loading (`new_library_from_data`). Fast math is disabled by default.

Sources: [src/runtime/metal.cpp:175-228]()

## Device Memory Management

GPU runtimes implement `halide_device_malloc` and `halide_device_free` to manage device memory. CUDA includes a free list for allocation reuse when caching is enabled.

**Device Memory Allocation**

```mermaid
flowchart TD
    DeviceMalloc["halide_xxx_device_malloc"] --> CheckAlloc{"Buffer already\nhas device ptr?"}
    CheckAlloc -->|Yes| Validate["validate_device_pointer"]
    CheckAlloc -->|No| CheckCache{"Caching\nenabled?"}
    
    CheckCache -->|Yes CUDA| SearchFreeList["Search free_list\n(CUDA only)"]
    CheckCache -->|No| AllocNew["Allocate new memory"]
    
    SearchFreeList --> Found{"Found\nsuitable?"}
    Found -->|Yes| ReuseAlloc["Reuse allocation"]
    Found -->|No| AllocNew
    
    AllocNew --> CUDAAlloc["CUDA: cuMemAlloc"]
    AllocNew --> OpenCLAlloc["OpenCL: clCreateBuffer"]
    AllocNew --> MetalAlloc["Metal: newBufferWithLength"]
    
    CUDAAlloc --> SetDevice["Set buf->device"]
    OpenCLAlloc --> SetDevice
    MetalAlloc --> SetDevice
    ReuseAlloc --> SetDevice
    
    SetDevice --> SetInterface["Set buf->device_interface"]
    SetInterface --> Validate
    Validate --> Return["Return success"]
```

Sources: [src/runtime/cuda.cpp:770-869](), [src/runtime/opencl.cpp:870-934](), [src/runtime/metal.cpp:810-882]()

### CUDA Allocation Caching

CUDA runtime implements a free list that reuses allocations when `halide_can_reuse_device_allocations` returns true. Allocations are quantized to reduce fragmentation.

**CUDA Free List Management**

```mermaid
flowchart TD
    DeviceFree["halide_cuda_device_free"] --> CheckCaching{"Caching\nenabled?"}
    CheckCaching -->|Yes| AddToFreeList["Add to free_list"]
    CheckCaching -->|No| FreeImmediate["cuMemFree immediately"]
    
    AddToFreeList --> CreateItem["Allocate FreeListItem"]
    CreateItem --> StoreInfo["Store: ptr, size, ctx, stream"]
    StoreInfo --> PrependList["Prepend to free_list"]
    
    PrependList --> NextAlloc["Next allocation"]
    NextAlloc --> SearchList["Search free_list"]
    SearchList --> BestFit["Best-fit search\n(size >= request\nand size < request*8/7)"]
    
    BestFit --> FoundMatch{"Match\nfound?"}
    FoundMatch -->|Yes| RemoveFromList["Remove from list"]
    FoundMatch -->|No| AllocNew["cuMemAlloc new"]
    
    RemoveFromList --> ReusePtr["Return ptr to user"]
    AllocNew --> ReusePtr
    
    ReleaseUnused["halide_cuda_release_unused_device_allocations"] --> FreeAll["Free all items in free_list"]
```

Sources: [src/runtime/cuda.cpp:639-713](), [src/runtime/cuda.cpp:770-869]()

### OpenCL Device Handle

OpenCL uses a custom `device_handle` structure to support sub-buffers with offsets, enabling cropping operations.

```cpp
struct device_handle {
    uint64_t offset;  // Offset within the cl_mem buffer
    cl_mem mem;       // OpenCL memory object
};
```

Sources: [src/runtime/opencl.cpp:315-321]()

## Buffer Copy Operations

The runtime implements `copy_to_host` and `copy_to_device` to transfer data between host and device memory. Multi-dimensional copies are handled recursively.

**Buffer Copy Operations**

```mermaid
flowchart TD
    CopyToDevice["copy_to_device"] --> HostDirty{"host_dirty\nflag set?"}
    HostDirty -->|No| Skip["Skip copy"]
    HostDirty -->|Yes| CheckDevice{"Device\nallocated?"}
    
    CheckDevice -->|No| Malloc["halide_device_malloc"]
    CheckDevice -->|Yes| DoCopy["Perform copy"]
    Malloc --> DoCopy
    
    DoCopy --> CUDACopy["CUDA: cuMemcpyHtoD\nor cuMemcpyHtoDAsync"]
    DoCopy --> OpenCLCopy["OpenCL:\nclEnqueueWriteBuffer"]
    DoCopy --> MetalCopy["Metal:\nCopy to buffer contents"]
    
    CUDACopy --> ClearHostDirty["Clear host_dirty flag"]
    OpenCLCopy --> ClearHostDirty
    MetalCopy --> ClearHostDirty
    
    CopyToHost["copy_to_host"] --> DevDirty{"device_dirty\nflag set?"}
    DevDirty -->|No| Skip2["Skip copy"]
    DevDirty -->|Yes| DoCopyBack["Perform copy"]
    
    DoCopyBack --> CUDACopyBack["CUDA: cuMemcpyDtoH\nor cuMemcpyDtoHAsync"]
    DoCopyBack --> OpenCLCopyBack["OpenCL:\nclEnqueueReadBuffer"]
    DoCopyBack --> MetalCopyBack["Metal:\nRead buffer contents"]
    
    CUDACopyBack --> ClearDevDirty["Clear device_dirty flag"]
    OpenCLCopyBack --> ClearDevDirty
    MetalCopyBack --> ClearDevDirty
```

Sources: [src/runtime/device_interface.cpp:30-54](), [src/runtime/device_interface.cpp:154-205](), [src/runtime/cuda.cpp:987-1085](), [src/runtime/opencl.cpp:937-1020]()

### Multi-Dimensional Copy Implementation

OpenCL and CUDA implement recursive multi-dimensional copy using the `device_copy` structure from `device_buffer_utils.h`.

Sources: [src/runtime/opencl.cpp:937-988](), [src/runtime/cuda.cpp:987-1035]()

## Error Handling and Debugging

Each runtime implements error handling that converts API-specific error codes into Halide error codes and messages.

**Error Reporting Flow**

```mermaid
flowchart TD
    GPUCall["GPU API call"] --> CheckResult{"Return\nvalue OK?"}
    CheckResult -->|Success| ReturnSuccess["Return halide_error_code_success"]
    CheckResult -->|Error| MapError["Map to error name"]
    
    MapError --> CUDAError["CUDA:\nget_cuda_error_name(CUresult)"]
    MapError --> OpenCLError["OpenCL:\nget_opencl_error_name(cl_int)"]
    MapError --> MetalError["Metal:\nNSError localizedDescription"]
    
    CUDAError --> FormatMessage["error_cuda()"]
    OpenCLError --> FormatMessage2["error_opencl()"]
    MetalError --> FormatMessage3["halide_error()"]
    
    FormatMessage --> HalideError["halide_error()\nReport to user_context"]
    FormatMessage2 --> HalideError
    FormatMessage3 --> HalideError
    
    HalideError --> ReturnCode["Return halide_error_code_gpu_device_error"]
```

Sources: [src/runtime/cuda.cpp:109-116](), [src/runtime/opencl.cpp:107-113]()

### Debug Output

Runtime operations can output debug information when `DEBUG_RUNTIME` is defined. This includes timing information and detailed operation traces.

Sources: [src/runtime/cuda.cpp:277-284](), [src/runtime/opencl.cpp:282-284]()

## Runtime Configuration

GPU runtimes can be configured through environment variables and runtime API calls.

### Configuration Options

| Runtime | Environment Variable | Purpose |
|---------|---------------------|---------|
| OpenCL | `HL_OCL_PLATFORM_NAME` | Select specific OpenCL platform |
| OpenCL | `HL_OCL_DEVICE_TYPE` | Filter devices by type (cpu/gpu/acc) |
| OpenCL | `HL_OCL_BUILD_OPTIONS` | Additional OpenCL build options |
| CUDA | `HL_CUDA_JIT_MAX_REGISTERS` | Override max registers per thread |
| All | `HL_GPU_DEVICE` (via `halide_get_gpu_device`) | Select device by index |

Sources: [src/runtime/opencl.cpp:126-181](), [src/runtime/cuda.cpp:535-538]()

### Custom Context Handlers

CUDA and OpenCL allow users to provide custom context acquisition and release handlers:

```cpp
// CUDA custom context
halide_set_cuda_acquire_context(my_acquire_context);
halide_set_cuda_release_context(my_release_context);

// CUDA custom stream selection
halide_set_cuda_get_stream(my_get_stream);
```

Sources: [src/runtime/cuda.cpp:234-258]()

## Device Capability Queries

Runtimes provide functions to query device capabilities:

- `halide_opencl_compute_capability`: Returns OpenCL version (major.minor)
- `halide_cuda_compute_capability`: Returns CUDA compute capability
- `halide_metal_acquire_context`: Provides device and queue objects for capability queries

Sources: [src/runtime/opencl.cpp:715-758](), [src/runtime/cuda.cpp:1268-1310]()

## Context Cleanup and Teardown

GPU contexts are released using `halide_<api>_device_release`, which synchronizes pending work, frees cached allocations, and destroys the context.

**Context Release Sequence**

```mermaid
flowchart TD
    DeviceRelease["halide_xxx_device_release"] --> Sync["Synchronize device"]
    Sync --> ClearCache["Release compilation cache"]
    ClearCache --> FreeMem["Free cached allocations"]
    FreeMem --> DestroyCtx["Destroy context"]
    
    DestroyCtx --> CUDADestroy["CUDA:\ncuCtxDestroy"]
    DestroyCtx --> OpenCLDestroy["OpenCL:\nclReleaseCommandQueue\nclReleaseContext"]
    DestroyCtx --> MetalDestroy["Metal:\nRelease NSObjects"]
    
    CUDADestroy --> ClearGlobal["Clear global context"]
    OpenCLDestroy --> ClearGlobal
    MetalDestroy --> ClearGlobal
```

Sources: [src/runtime/cuda.cpp:715-768](), [src/runtime/opencl.cpp:827-868](), [src/runtime/metal.cpp:972-1029]()

## Related Pages

- For general Halide IR information, see [IR and Optimization](#4)
- For memory management details, see [Memory and Buffer System](#6)
- For target-specific information, see [Code Generation](#5)
- For CPU scheduling, see [Scheduling API](#3.2)

---

# Page: Execution Models

# Execution Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Generator.cpp](src/Generator.cpp)
- [src/Generator.h](src/Generator.h)
- [src/JITModule.cpp](src/JITModule.cpp)
- [src/JITModule.h](src/JITModule.h)
- [src/LLVM_Headers.h](src/LLVM_Headers.h)
- [src/LLVM_Output.cpp](src/LLVM_Output.cpp)
- [src/LLVM_Output.h](src/LLVM_Output.h)
- [src/Module.cpp](src/Module.cpp)
- [src/Module.h](src/Module.h)
- [test/generator/metadata_tester_aottest.cpp](test/generator/metadata_tester_aottest.cpp)
- [test/generator/metadata_tester_generator.cpp](test/generator/metadata_tester_generator.cpp)
- [test/generator/stubtest_aottest.cpp](test/generator/stubtest_aottest.cpp)
- [test/generator/stubtest_generator.cpp](test/generator/stubtest_generator.cpp)
- [test/generator/stubtest_jittest.cpp](test/generator/stubtest_jittest.cpp)
- [test/generator/stubuser_aottest.cpp](test/generator/stubuser_aottest.cpp)
- [test/generator/stubuser_generator.cpp](test/generator/stubuser_generator.cpp)

</details>



## Purpose and Scope

This page describes Halide's two primary execution models: **Just-In-Time (JIT)** compilation and **Ahead-Of-Time (AOT)** compilation. JIT compilation compiles and executes Halide code within the same process, while AOT compilation produces standalone artifacts (object files, static libraries, headers) for integration into external build systems.

For details on the JIT infrastructure itself, see [JIT Compilation System](#8.1). For details on AOT output generation and packaging, see [AOT Compilation and Packaging](#8.2). For information on how Generators work with both models, see [Generator Framework](#3.3).

---

## Execution Model Comparison

Halide provides two distinct paths from pipeline definition to execution, each optimized for different use cases.

### JIT Compilation Model

In JIT mode, Halide code is compiled to machine code at runtime and executed immediately within the same process. The compilation happens through LLVM's ORC JIT infrastructure, which dynamically links the generated code with the Halide runtime and any dependencies.

**Key characteristics:**
- Compilation happens at runtime via `realize()` or callable interfaces
- No separate build step required
- Immediate execution in the same process
- Runtime overhead from compilation (first call only)
- Uses `llvm::orc::LLJIT` for dynamic compilation [src/JITModule.cpp:189]
- Enables runtime parameter tuning and experimentation

### AOT Compilation Model

In AOT mode, Halide generates standalone compilation artifacts that can be linked into other applications. The compilation happens as part of the build process, producing C-compatible interfaces.

**Key characteristics:**
- Compilation happens at build time
- Produces object files, static libraries, and C headers
- Zero runtime compilation overhead
- Suitable for deployment and production use
- Integrates with standard build systems (Make, CMake, Bazel)
- Outputs controlled via `OutputFileType` enum [src/Module.h:26-48]

---

## Compilation Flow Comparison

The following diagram illustrates how the same Generator can be used in both JIT and AOT workflows:

```mermaid
graph TD
    GEN["Generator::generate()"]
    
    subgraph "JIT Path"
        JIT_API["JIT API Entry Points"]
        REALIZE["buffer.realize()"]
        CALLABLE["create_callable_from_generator()"]
        STUB_JIT["GeneratorStub::generate()"]
        
        JIT_API --> REALIZE
        JIT_API --> CALLABLE
        JIT_API --> STUB_JIT
        
        REALIZE --> JIT_COMPILE["Pipeline::compile_jit()"]
        CALLABLE --> JIT_COMPILE
        STUB_JIT --> JIT_COMPILE
        
        JIT_COMPILE --> JITMOD["JITModule::compile_module()"]
        JITMOD --> LLJIT["llvm::orc::LLJIT"]
        LLJIT --> CTORS["Run Constructors"]
        CTORS --> EXEC_JIT["Execute: main_function()"]
    end
    
    subgraph "AOT Path"
        AOT_API["AOT API Entry Points"]
        GEN_MAIN["generate_filter_main()"]
        ADD_LIB["add_halide_library (CMake)"]
        PIPE_COMPILE["Pipeline::compile_to_*()"]
        
        AOT_API --> GEN_MAIN
        AOT_API --> ADD_LIB
        AOT_API --> PIPE_COMPILE
        
        GEN_MAIN --> MOD_COMPILE["Module::compile()"]
        ADD_LIB --> MOD_COMPILE
        PIPE_COMPILE --> MOD_COMPILE
        
        MOD_COMPILE --> LLVM_MOD["compile_module_to_llvm_module()"]
        LLVM_MOD --> OUTPUTS["Output Generation"]
        
        OUTPUTS --> OBJ["Object Files (.o/.obj)"]
        OUTPUTS --> LIB["Static Library (.a/.lib)"]
        OUTPUTS --> HDR["C Header (.h)"]
        OUTPUTS --> SRC["C++ Source (.cpp)"]
        
        OBJ --> LINK["Link with Application"]
        LIB --> LINK
        HDR --> INCLUDE["#include in App Code"]
        SRC --> COMPILE_SEP["Compile Separately"]
        
        INCLUDE --> APP_CODE["Application Code"]
        COMPILE_SEP --> LINK
        LINK --> APP_EXE["Application Executable"]
        APP_EXE --> EXEC_AOT["Execute"]
    end
    
    GEN --> JIT_API
    GEN --> AOT_API
```

**Sources:** [src/Generator.h:1-260](), [src/JITModule.cpp:285-296](), [src/Module.cpp:562-583](), [src/Generator.cpp:649-857]()

---

## Generator Framework Integration

The `Generator` class provides a unified interface for defining pipelines that can be compiled via either JIT or AOT:

### Generator Structure

```mermaid
graph TB
    subgraph "Generator Definition"
        GCLASS["class MyGenerator : public Generator&lt;MyGenerator&gt;"]
        INPUTS["Input&lt;T&gt; declarations"]
        OUTPUTS["Output&lt;T&gt; declarations"]
        PARAMS["GeneratorParam&lt;T&gt; declarations"]
        GEN_METHOD["void generate()"]
        SCHED_METHOD["void schedule()"]
        
        GCLASS --> INPUTS
        GCLASS --> OUTPUTS
        GCLASS --> PARAMS
        GCLASS --> GEN_METHOD
        GCLASS --> SCHED_METHOD
    end
    
    subgraph "JIT Usage"
        STUB_H["MyGenerator.stub.h"]
        STUB_GEN["Stub::generate(context, inputs, params)"]
        STUB_OUT["Outputs struct with Funcs"]
        STUB_REALIZE["outputs.realize()"]
        
        STUB_H --> STUB_GEN
        STUB_GEN --> STUB_OUT
        STUB_OUT --> STUB_REALIZE
    end
    
    subgraph "AOT Usage"
        REG["HALIDE_REGISTER_GENERATOR"]
        GENGEN["gengen command-line tool"]
        CMAKE["add_halide_library()"]
        FILES["Generated artifacts"]
        
        REG --> GENGEN
        REG --> CMAKE
        GENGEN --> FILES
        CMAKE --> FILES
    end
    
    GCLASS -.generates.-> STUB_H
    GCLASS -.registers.-> REG
```

**Sources:** [src/Generator.h:5-259](), [src/Generator.cpp:126-288]()

### JIT Generator Usage Example

From the test code, JIT usage through stubs looks like:

```cpp
// Generated stub provides type-safe interface
StubTest::GeneratorParams gp;
auto gen = StubTest::generate(
    context,
    {
        buffer_input,      // typed_buffer_input
        buffer_input,      // untyped_buffer_input
        {buffer_input, buffer_input},
        Func(simple_input),
        {Func(array_input[0]), Func(array_input[1])},
        1.25f,            // float_arg
        int_args_expr     // int_arg array
    },
    gp);

// Execute via realize()
Realization output = gen.simple_output.realize({kSize, kSize, 3});
```

**Sources:** [test/generator/stubtest_jittest.cpp:48-116]()

### AOT Generator Usage Example

AOT compilation produces C-compatible interfaces:

```cpp
// Generated header provides C interface
#include "stubtest.h"

// Call compiled function directly
stubtest(
    buffer_input,
    buffer_input,
    array_buffer_input0, array_buffer_input1,
    simple_input,
    array_input0, array_input1,
    1.25f,
    33, 66,
    simple_output,
    tuple_output0, tuple_output1,
    // ... outputs ...
);
```

**Sources:** [test/generator/stubtest_aottest.cpp:47-103]()

---

## Output File Types

AOT compilation can produce multiple output types, controlled by the `OutputFileType` enum:

| Output Type | Extension | Multi-target | Purpose |
|------------|-----------|--------------|---------|
| `object` | `.o` / `.obj` | Yes | Linkable object file |
| `static_library` | `.a` / `.lib` | No | Archive of object files |
| `c_header` | `.h` | No | C function declarations |
| `c_source` | `.halide_generated.cpp` | No | Standalone C++ source |
| `assembly` | `.s` | Yes | Human-readable assembly |
| `bitcode` | `.bc` | Yes | LLVM IR bitcode |
| `llvm_assembly` | `.ll` | Yes | LLVM IR assembly |
| `cpp_stub` | `.stub.h` | No | C++ Generator stub |
| `registration` | `.registration.cpp` | No | Auto-registration code |
| `schedule` | `.schedule.h` | No | Auto-schedule results |
| `stmt` | `.stmt` | Yes | Halide IR dump |
| `python_extension` | `.py.cpp` | No | Python binding code |
| `pytorch_wrapper` | `.pytorch.h` | No | PyTorch integration |

**Sources:** [src/Module.h:26-48](), [src/Module.cpp:30-58]()

### Multi-target Outputs

Outputs marked as "multi-target" generate separate files for each sub-target when using `compile_multitarget()`. Non-multi outputs are shared across all targets.

```mermaid
graph LR
    subgraph "Input"
        PIPELINE["Pipeline"]
        TARGETS["Targets: x86-64, arm-64, wasm"]
    end
    
    subgraph "Multi-target Outputs"
        OBJ_X86["filter-x86-64.o"]
        OBJ_ARM["filter-arm-64.o"]
        OBJ_WASM["filter-wasm.o"]
    end
    
    subgraph "Single Outputs"
        HEADER["filter.h"]
        LIB["filter.a (contains all .o files)"]
    end
    
    PIPELINE --> OBJ_X86
    PIPELINE --> OBJ_ARM
    PIPELINE --> OBJ_WASM
    PIPELINE --> HEADER
    
    OBJ_X86 --> LIB
    OBJ_ARM --> LIB
    OBJ_WASM --> LIB
    
    TARGETS -.specifies.-> OBJ_X86
    TARGETS -.specifies.-> OBJ_ARM
    TARGETS -.specifies.-> OBJ_WASM
```

**Sources:** [src/Module.h:61-78](), [src/Module.h:245-250]()

---

## Compilation Pipeline Internals

Both JIT and AOT share the same lowering pipeline but diverge at code generation:

```mermaid
graph TD
    FUNC["Func Definition"]
    SCHEDULE["Apply Schedule"]
    LOWER["lower() - IR Lowering Pipeline"]
    MODULE["Module with LoweredFunc"]
    
    FUNC --> SCHEDULE
    SCHEDULE --> LOWER
    LOWER --> MODULE
    
    MODULE --> BRANCH{Execution Model}
    
    subgraph "JIT Branch"
        JIT_LLVM["compile_module_to_llvm_module()"]
        JIT_CTX["Create JITModule with context"]
        JIT_ADDMOD["LLJIT::addIRModule()"]
        JIT_SYM["Symbol Resolution"]
        JIT_LINK["Link Dependencies"]
        
        BRANCH -->|JIT| JIT_LLVM
        JIT_LLVM --> JIT_CTX
        JIT_CTX --> JIT_ADDMOD
        JIT_ADDMOD --> JIT_SYM
        JIT_SYM --> JIT_LINK
    end
    
    subgraph "AOT Branch"
        AOT_LLVM["compile_module_to_llvm_module()"]
        AOT_RESOLVE["resolve_submodules()"]
        AOT_EMIT["emit_file()"]
        AOT_OBJ["Object Code"]
        AOT_ARCHIVE["create_static_library()"]
        
        BRANCH -->|AOT| AOT_LLVM
        AOT_LLVM --> AOT_RESOLVE
        AOT_RESOLVE --> AOT_EMIT
        AOT_EMIT --> AOT_OBJ
        AOT_OBJ --> AOT_ARCHIVE
    end
```

**Sources:** [src/JITModule.cpp:298-453](), [src/Module.cpp:562-650](), [src/LLVM_Output.cpp:441-459]()

### Key Compilation Functions

| Function | File | Purpose |
|----------|------|---------|
| `JITModule::compile_module()` | [src/JITModule.cpp:298-453]() | Compile LLVM module for JIT execution |
| `Module::compile()` | [src/Module.cpp:562-650]() | Compile module to AOT outputs |
| `compile_module_to_llvm_module()` | [src/LLVM_Output.cpp:441-443]() | Generate LLVM IR from Halide Module |
| `compile_llvm_module_to_object()` | [src/LLVM_Output.cpp:445-447]() | Generate object file from LLVM IR |
| `create_static_library()` | [src/LLVM_Output.h:54-55]() | Package objects into `.a`/`.lib` archive |

---

## Runtime Linking and Dependencies

### JIT Runtime Linking

JIT modules maintain a dependency chain and resolve symbols dynamically:

```mermaid
graph TB
    subgraph "JIT Module Dependencies"
        USERMOD["User JITModule"]
        DEP1["Dependency Module 1"]
        DEP2["Dependency Module 2"]
        SHARED["JITSharedRuntime"]
        
        USERMOD -->|"add_dependency()"| DEP1
        USERMOD -->|"add_dependency()"| DEP2
        DEP1 -->|"auto-added"| SHARED
        DEP2 -->|"auto-added"| SHARED
    end
    
    subgraph "Symbol Resolution"
        SYMLOOKUP["HalideJITMemoryManager::getSymbolAddress()"]
        EXPORTS1["dep1.exports()"]
        EXPORTS2["dep2.exports()"]
        DLSYM["SectionMemoryManager::getSymbolAddress()"]
        
        SYMLOOKUP --> EXPORTS1
        SYMLOOKUP --> EXPORTS2
        SYMLOOKUP --> DLSYM
    end
    
    USERMOD -.resolve.-> SYMLOOKUP
```

**Sources:** [src/JITModule.cpp:230-271](), [src/JITModule.cpp:403-420](), [src/JITModule.cpp:538-542]()

### AOT Runtime Linking

AOT-compiled code links against the Halide runtime library at application link time:

```mermaid
graph LR
    subgraph "AOT Artifacts"
        FILTER_H["filter.h"]
        FILTER_A["filter.a"]
        RUNTIME_A["libHalideRuntime.a"]
    end
    
    subgraph "User Application"
        APP_CPP["app.cpp"]
        APP_O["app.o"]
    end
    
    FILTER_H -.#include.-> APP_CPP
    APP_CPP --> COMPILE["Compile"]
    COMPILE --> APP_O
    
    APP_O --> LINKER["Linker"]
    FILTER_A --> LINKER
    RUNTIME_A --> LINKER
    
    LINKER --> EXE["Executable"]
```

**Sources:** [src/Module.cpp:626-649](), [src/Module.h:229-232]()

---

## Use Cases and Trade-offs

### When to Use JIT

**Advantages:**
- Rapid prototyping and development
- Runtime parameter tuning
- Interactive applications (e.g., image processing tools)
- Auto-tuning and auto-scheduling experiments
- Python bindings and dynamic languages

**Disadvantages:**
- First-call compilation overhead
- Larger memory footprint (includes LLVM)
- Not suitable for embedded/constrained environments
- Platform must support JIT compilation

**Typical usage pattern:**

```cpp
// Development/prototyping
Func my_pipeline = create_pipeline(params);
Buffer<float> output = my_pipeline.realize({1024, 1024});
```

**Sources:** [src/JITModule.cpp:285-296](), [test/generator/stubtest_jittest.cpp:48-145]()

### When to Use AOT

**Advantages:**
- Zero runtime compilation overhead
- Smaller deployment size (no LLVM required)
- Predictable performance characteristics
- Cross-compilation support
- Integration with standard build systems
- Suitable for production deployment

**Disadvantages:**
- Requires separate build step
- Less flexible at runtime
- Harder to experiment with scheduling

**Typical usage pattern:**

```bash
# Build time
./generator -g my_filter -o build/ target=host

# Runtime (C++)
#include "my_filter.h"
my_filter(input.data(), output.data());
```

**Sources:** [src/Module.cpp:562-650](), [src/Generator.cpp:649-857](), [test/generator/stubtest_aottest.cpp:47-103]()

---

## Command-Line AOT Compilation

The `generate_filter_main()` function provides a command-line interface for AOT compilation:

```bash
# Basic usage
./my_generator -g generator_name -f function_name -o output_dir \
  -e object,static_library,c_header target=host-avx2

# Multiple targets
./my_generator -g my_filter -o build/ \
  target=host-avx2,host-arm-64

# With generator params
./my_generator -g my_filter -o build/ \
  target=host tile_size=8 vectorize=true
```

**Command-line flags:**

| Flag | Description |
|------|-------------|
| `-g` | Generator name (from `HALIDE_REGISTER_GENERATOR`) |
| `-f` | Output function name |
| `-o` | Output directory |
| `-e` | Comma-separated list of output types |
| `-n` | Base name for output files |
| `-r` | Generate standalone runtime |

**Sources:** [src/Generator.cpp:649-857]()

---

## Summary

Halide's dual execution model provides flexibility for different use cases:

- **JIT compilation** (`JITModule`, `realize()`) for interactive development and experimentation
- **AOT compilation** (`Module::compile()`, `generate_filter_main()`) for production deployment

Both models share the same Generator framework and lowering pipeline, diverging only at the final code generation and linking stages. The choice between JIT and AOT depends on deployment requirements, performance needs, and development workflow preferences.

---

# Page: JIT Compilation System

# JIT Compilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/JITModule.cpp](src/JITModule.cpp)
- [src/JITModule.h](src/JITModule.h)
- [src/LLVM_Headers.h](src/LLVM_Headers.h)
- [src/LLVM_Output.cpp](src/LLVM_Output.cpp)
- [src/LLVM_Output.h](src/LLVM_Output.h)

</details>



## Purpose and Scope

The JIT Compilation System manages the compilation and execution of Halide pipelines at runtime using LLVM's ORC JIT infrastructure. This system handles:

- Compilation of Halide IR to native machine code in-process
- Dynamic linking and symbol resolution between JIT modules
- Management of shared runtime components (MainShared, GPU runtimes)
- Customization of runtime behavior through handler hooks
- Dependency tracking and module lifecycle management

For ahead-of-time compilation to static libraries and object files, see [AOT Compilation and Packaging](#8.2). For the lowering pipeline that produces IR for JIT compilation, see [Lowering Pipeline Overview](#4.1).

**Sources:** [src/JITModule.h:1-352](), [src/JITModule.cpp:1-100]()

---

## Core Components

### JITModule Structure

The `JITModule` class is the primary interface for JIT-compiled code. It wraps an `IntrusivePtr<JITModuleContents>` which holds the actual JIT state.

```mermaid
graph TB
    JM[JITModule]
    JMC[JITModuleContents]
    
    JM --> |"IntrusivePtr"| JMC
    
    JMC --> LLJIT["llvm::orc::LLJIT*<br/>JIT engine"]
    JMC --> CONTEXT["llvm::LLVMContext*<br/>LLVM context"]
    JMC --> EXPORTS["map&lt;string, Symbol&gt;<br/>exported symbols"]
    JMC --> DEPS["vector&lt;JITModule&gt;<br/>dependencies"]
    JMC --> DTOR["CtorDtorRunner*<br/>destructor runner"]
    JMC --> EP["Symbol entrypoint<br/>main function"]
    JMC --> ARGV["Symbol argv_entrypoint<br/>argv wrapper"]
    
    EXPORTS --> SYM1["Symbol {void* address}"]
    EXPORTS --> SYM2["Symbol {void* address}"]
    
    DEPS --> DEP1[JITModule dep1]
    DEPS --> DEP2[JITModule dep2]
```

**Key Members:**

| Field | Type | Purpose |
|-------|------|---------|
| `jit_module` | `IntrusivePtr<JITModuleContents>` | Reference-counted pointer to JIT state |
| `exports` | `map<string, Symbol>` | Named symbols available to dependents |
| `JIT` | `unique_ptr<llvm::orc::LLJIT>` | LLVM ORC JIT execution engine |
| `context` | `unique_ptr<llvm::LLVMContext>` | LLVM context for IR |
| `dependencies` | `vector<JITModule>` | Modules this one depends on |
| `entrypoint` | `Symbol` | Main pipeline function pointer |
| `argv_entrypoint` | `Symbol` | Wrapper taking `void**` arguments |

**Sources:** [src/JITModule.h:146-258](), [src/JITModule.cpp:173-196]()

### Symbol Representation

Symbols represent executable code or data addresses with minimal overhead:

```cpp
struct Symbol {
    void *address = nullptr;
};
```

Symbols are stored in the exports map and can be looked up by name. The `find_symbol_by_name()` method searches both the current module and its dependencies recursively.

**Sources:** [src/JITModule.h:149-155](), [src/JITModule.cpp:487-499]()

---

## LLVM ORC JIT Infrastructure

### JIT Engine Configuration

The system uses LLVM's ORC (On-Request Compilation) JIT via the `LLJIT` class. Configuration occurs in `compile_module()`:

```mermaid
graph TD
    START[compile_module entry]
    
    START --> INIT[CodeGen_LLVM::initialize_llvm]
    INIT --> ATTRS[set_function_attributes_from_halide_target_options]
    ATTRS --> OPTS[get_target_options]
    OPTS --> TM[Build TargetMachine]
    
    TM --> TRIPLE["TargetMachineBuilder<br/>triple, options, opt level"]
    TRIPLE --> CB[Configure CompilerBuilder]
    CB --> LB[Configure LinkerBuilder]
    
    LB --> |x86-32, ARM-32, Windows| RTDYLD["RTDyldObjectLinkingLayer<br/>HalideJITMemoryManager"]
    LB --> |Other platforms| OBJ["ObjectLinkingLayer<br/>default linker"]
    
    RTDYLD --> BUILD[LLJITBuilder::create]
    OBJ --> BUILD
    
    BUILD --> LLJIT["llvm::orc::LLJIT instance"]
    LLJIT --> CTORS[Extract constructors]
    LLJIT --> DTORS[Extract destructors]
```

**Platform-Specific Linking:**

The system chooses between two linking strategies based on target architecture:

| Target | Linker | Reason |
|--------|--------|--------|
| x86-32 | `RTDyldObjectLinkingLayer` | Workaround for R_386_PLT32 relocation |
| ARM-32 | `RTDyldObjectLinkingLayer` | ELF object compatibility |
| Windows | `RTDyldObjectLinkingLayer` | EH frame registration issues |
| Other | `ObjectLinkingLayer` | Modern JIT linker |

**Sources:** [src/JITModule.cpp:298-384](), [src/JITModule.cpp:342-378]()

### Target Machine Setup

Target machine configuration determines code generation parameters:

```mermaid
graph LR
    MODULE["llvm::Module<br/>getTargetTriple()"]
    
    MODULE --> TMB["JITTargetMachineBuilder"]
    TMB --> |setOptions| OPTS["TargetOptions"]
    TMB --> |setCodeGenOptLevel| OPT["Aggressive"]
    TMB --> |setCodeModel| CM["Medium for RISC-V"]
    
    TMB --> CREATE[createTargetMachine]
    CREATE --> TM["unique_ptr&lt;TargetMachine&gt;"]
    
    TM --> DL["DataLayout validation"]
    DL --> COMPILER["TMOwningSimpleCompiler"]
```

**Special Cases:**
- RISC-V targets use `CodeModel::Medium` to handle larger address spaces
- Data layout is validated against the module's expected layout

**Sources:** [src/JITModule.cpp:316-339]()

---

## Compilation Flow

### Module Compilation Pipeline

```mermaid
graph TB
    ENTRY[JITModule constructor]
    
    ENTRY --> LLVM[compile_module_to_llvm_module]
    LLVM --> DEPS[Collect dependencies]
    DEPS --> RUNTIME[JITSharedRuntime::get]
    
    RUNTIME --> SR1[MainShared runtime]
    RUNTIME --> SR2[GPU runtimes if needed]
    
    SR1 --> MERGE[Merge with user deps]
    SR2 --> MERGE
    
    MERGE --> COMPILE[compile_module]
    
    COMPILE --> INITLLVM[Initialize LLVM]
    COMPILE --> SETATTRS[Set function attributes]
    COMPILE --> BUILDTM[Build TargetMachine]
    COMPILE --> CREATELLJIT[Create LLJIT]
    
    CREATELLJIT --> TSM["ThreadSafeModule<br/>(module, context)"]
    TSM --> ADDMOD[LLJIT::addIRModule]
    
    ADDMOD --> RESOLV[Resolve dependencies]
    RESOLV --> SYMS[Define absoluteSymbols]
    
    SYMS --> GETFN[compile_and_get_function]
    GETFN --> |Lookup symbol| JITLOOKUP[LLJIT::lookup]
    JITLOOKUP --> |Triggers codegen| ADDR["ExecutorAddr"]
    
    ADDR --> CTORRUN[Run constructors]
    CTORRUN --> STORE[Store in JITModuleContents]
    
    STORE --> EXPORTS[Update exports map]
    STORE --> DTORSTORE[Store dtorRunner]
    STORE --> ENTRYPT[Store entrypoint]
```

**Key Steps:**

1. **LLVM Module Generation:** `compile_module_to_llvm_module()` converts Halide IR to LLVM IR
2. **Runtime Collection:** `JITSharedRuntime::get()` provides necessary runtime modules
3. **LLJIT Setup:** Configure target machine, create JIT engine with appropriate linker
4. **Module Addition:** Wrap module in `ThreadSafeModule`, add to JIT
5. **Symbol Resolution:** Define symbols from dependencies using `absoluteSymbols`
6. **Function Compilation:** `compile_and_get_function()` triggers JIT compilation on lookup
7. **Constructor Execution:** Run module constructors via `CtorDtorRunner`
8. **State Storage:** Cache compiled symbols, entrypoints, and destructor runner

**Sources:** [src/JITModule.cpp:285-296](), [src/JITModule.cpp:298-453](), [src/JITModule.cpp:211-227]()

---

## Symbol Resolution and Dependencies

### HalideJITMemoryManager

Custom memory manager that extends `SectionMemoryManager` to resolve symbols from dependent JIT modules:

```mermaid
graph TB
    MGR[HalideJITMemoryManager]
    
    MGR --> |"vector&lt;JITModule&gt;"| DEPS[dependencies]
    
    LOOKUP[getSymbolAddress request]
    LOOKUP --> SEARCH1[Search module exports]
    
    SEARCH1 --> |Found| RET1[Return address]
    SEARCH1 --> |Not found, starts with '_'| SEARCH2[Try without underscore]
    SEARCH2 --> |Found| RET2[Return address]
    SEARCH2 --> |Not found| BASE[SectionMemoryManager::getSymbolAddress]
    
    BASE --> |Found| RET3[Return address]
    BASE --> |Not found, i386| SPECIAL[Check __udivdi3]
    SPECIAL --> |Match| RET4[Return builtin address]
    SPECIAL --> |No match| ERROR[internal_assert failure]
```

**Symbol Search Order:**
1. Search each dependency's exports map for exact name match
2. If name starts with `_`, retry without the underscore (platform ABI variations)
3. Fall back to `SectionMemoryManager::getSymbolAddress()` for system symbols
4. Special case: on i386, provide `__udivdi3` helper function

**Sources:** [src/JITModule.cpp:230-277]()

### Dependency Graph Management

Dependencies form a directed acyclic graph (DAG). Circular dependencies are prevented:

```cpp
void JITModule::add_dependency(JITModule &dep) {
    std::set<const JITModuleContents *> already_seen;
    internal_assert(!module_already_in_graph(dep.jit_module.get(), 
                                              jit_module.get(), 
                                              already_seen)) 
        << "JITModule::add_dependency: creating circular dependency graph.\n";
    jit_module->dependencies.push_back(dep);
}
```

The `module_already_in_graph()` function performs depth-first search to detect cycles.

**Sources:** [src/JITModule.cpp:518-542]()

### Symbol Export and Import

Modules export symbols for use by dependents and import symbols from dependencies:

```mermaid
graph LR
    MOD1[Module A]
    MOD2[Module B]
    MOD3[Module C]
    
    MOD1 --> |exports| E1["halide_malloc<br/>halide_free<br/>halide_error"]
    MOD2 --> |exports| E2["pipeline_func<br/>pipeline_func_argv"]
    
    MOD2 --> |depends on| MOD1
    MOD3 --> |depends on| MOD2
    MOD3 --> |depends on| MOD1
    
    MOD3 --> |can access| E1
    MOD3 --> |can access| E2
```

**Export Mechanisms:**
- `add_symbol_for_export()`: Add pre-existing function pointer
- `add_extern_for_export()`: Add external C function with signature
- Automatic export: Main function and argv wrapper automatically exported

**Sources:** [src/JITModule.cpp:544-552](), [src/JITModule.cpp:404-420]()

---

## JITSharedRuntime

### Runtime Module Architecture

Shared runtime modules are cached globally and reused across JIT compilations to avoid redundant compilation of runtime functions:

```mermaid
graph TB
    subgraph "Runtime Kinds enum"
        MAIN[MainShared]
        OCL[OpenCL]
        MTL[Metal]
        CUDA[CUDA]
        HEX[Hexagon]
        D3D[D3D12Compute]
        VK[Vulkan]
        WG[WebGPU]
        OCLD[OpenCLDebug]
        MTLD[MetalDebug]
        CUDAD[CUDADebug]
        HEXD[HexagonDebug]
        D3DD[D3D12ComputeDebug]
        VKD[VulkanDebug]
        WGD[WebGPUDebug]
    end
    
    GET[JITSharedRuntime::get]
    GET --> CHECK{create flag?}
    
    CHECK --> |true| LOCK[shared_runtimes_mutex]
    LOCK --> ARRAY[static JITModule array]
    
    ARRAY --> |index RuntimeKind| MODULE{compiled?}
    MODULE --> |no| MAKEMOD[make_module]
    MODULE --> |yes| RETURN[Return cached module]
    
    MAKEMOD --> TARGET[Configure target features]
    TARGET --> INITMOD[get_initial_module_for_target]
    INITMOD --> EXPORTS[Collect weak linkage symbols]
    EXPORTS --> COMPMOD[compile_module]
    COMPMOD --> HOOKS[Hook runtime handlers]
    HOOKS --> CACHE[Cache in array]
    CACHE --> RETURN
```

**Runtime Module Selection:**

For a given target, `JITSharedRuntime::get()` returns a vector of runtime modules:

| Target Feature | Runtime Modules Included |
|----------------|--------------------------|
| (always) | MainShared |
| OpenCL | OpenCL or OpenCLDebug |
| Metal | Metal or MetalDebug |
| CUDA | CUDA or CUDADebug |
| HVX | Hexagon or HexagonDebug |
| D3D12Compute | D3D12Compute or D3D12ComputeDebug |
| Vulkan | Vulkan or VulkanDebug |
| WebGPU | WebGPU or WebGPUDebug |

Debug variants are selected when `Target::Debug` is set.

**Sources:** [src/JITModule.cpp:776-805](), [src/JITModule.cpp:807-930]()

### Dynamic Library Loading

GPU runtimes require loading platform-specific shared libraries:

```mermaid
graph TD
    LOAD[Load GPU runtime]
    
    LOAD --> |Metal| METAL{MTLCreateSystemDefaultDevice<br/>exists?}
    METAL --> |no| LOADMETAL[LoadLibraryPermanently<br/>Metal.framework]
    METAL --> |yes| SKIPMETAL[Already linked]
    
    LOAD --> |Vulkan| VULKAN{vkGetInstanceProcAddr<br/>exists?}
    VULKAN --> |no| CHECKVK[Check HL_VK_LOADER_LIB]
    CHECKVK --> TRYVK[Try libvulkan.1.dylib<br/>vulkan-1.dll<br/>libvulkan.so.1]
    VULKAN --> |yes| SKIPVK[Already linked]
    
    LOAD --> |WebGPU| WEBGPU{Check HL_WEBGPU_NATIVE_LIB}
    WEBGPU --> TRYWG[Try libwebgpu_dawn<br/>libwgpu<br/>webgpu_dawn.dll]
```

**Library Search Paths:**

Metal (macOS):
```
/System/Library/Frameworks/Metal.framework/Metal
```

Vulkan (priority order):
1. `$HL_VK_LOADER_LIB` environment variable
2. `libvulkan.1.dylib` / `vulkan-1.dll` / `libvulkan.so.1`
3. Unversioned variants and common paths

WebGPU (priority order):
1. `$HL_WEBGPU_NATIVE_LIB` environment variable  
2. Dawn implementation: `libwebgpu_dawn.so/.dylib/.dll`
3. wgpu implementation: `libwgpu.so/.dylib/.dll`

**Sources:** [src/JITModule.cpp:61-167]()

### Runtime Handler Hooking

When `MainShared` is compiled, the system hooks into runtime functions to enable customization:

```mermaid
graph LR
    COMPILE[Compile MainShared]
    
    COMPILE --> HOOK1[halide_set_custom_print]
    COMPILE --> HOOK2[halide_set_custom_malloc]
    COMPILE --> HOOK3[halide_set_custom_free]
    COMPILE --> HOOK4[halide_set_custom_do_task]
    COMPILE --> HOOK5[halide_set_custom_do_par_for]
    COMPILE --> HOOK6[halide_set_error_handler]
    COMPILE --> HOOK7[halide_set_custom_trace]
    COMPILE --> HOOK8[halide_set_custom_get_symbol]
    COMPILE --> HOOK9[halide_set_custom_load_library]
    COMPILE --> HOOK10[halide_set_custom_get_library_symbol]
    
    HOOK1 --> WRAPPER1[print_handler wrapper]
    HOOK2 --> WRAPPER2[malloc_handler wrapper]
    HOOK3 --> WRAPPER3[free_handler wrapper]
    
    WRAPPER1 --> CHECK{context->handlers<br/>override?}
    CHECK --> |yes| CUSTOM[Use context handler]
    CHECK --> |no| ACTIVE[Use active_handlers]
```

Each wrapper function checks if the `JITUserContext` has a custom handler; if not, it falls back to `active_handlers`.

**Sources:** [src/JITModule.cpp:932-1003]()

---

## Handler Customization

### JITHandlers Structure

The `JITHandlers` struct allows customization of runtime behavior:

```mermaid
graph TB
    HANDLERS[JITHandlers]
    
    HANDLERS --> PRINT["custom_print<br/>void (*)(JITUserContext*, const char*)"]
    HANDLERS --> MALLOC["custom_malloc<br/>void* (*)(JITUserContext*, size_t)"]
    HANDLERS --> FREE["custom_free<br/>void (*)(JITUserContext*, void*)"]
    HANDLERS --> DOTASK["custom_do_task<br/>int (*)(JITUserContext*, int (*)(JITUserContext*, int, uint8_t*), int, uint8_t*)"]
    HANDLERS --> DOPAR["custom_do_par_for<br/>int (*)(JITUserContext*, int (*)(JITUserContext*, int, uint8_t*), int, int, uint8_t*)"]
    HANDLERS --> ERROR["custom_error<br/>void (*)(JITUserContext*, const char*)"]
    HANDLERS --> TRACE["custom_trace<br/>int32_t (*)(JITUserContext*, const halide_trace_event_t*)"]
    HANDLERS --> GETSYM["custom_get_symbol<br/>void* (*)(const char*)"]
    HANDLERS --> LOADLIB["custom_load_library<br/>void* (*)(const char*)"]
    HANDLERS --> GETLIBSYM["custom_get_library_symbol<br/>void* (*)(void*, const char*)"]
    HANDLERS --> CUDAACQ["custom_cuda_acquire_context<br/>int32_t (*)(JITUserContext*, void**, bool)"]
    HANDLERS --> CUDAREL["custom_cuda_release_context<br/>int32_t (*)(JITUserContext*)"]
    HANDLERS --> CUDASTREAM["custom_cuda_get_stream<br/>int32_t (*)(JITUserContext*, void*, void**)"]
```

**Handler Priority:**

1. **Per-call context handlers:** Set in `JITUserContext::handlers`
2. **Active handlers:** Global handlers merged from defaults and runtime internals
3. **Runtime internal handlers:** Default implementations hooked from MainShared

**Sources:** [src/JITModule.h:35-127](), [src/JITModule.cpp:600-646]()

### Handler Merging Strategy

```cpp
void merge_handlers(JITHandlers &base, const JITHandlers &addins) {
    if (addins.custom_print) {
        base.custom_print = addins.custom_print;
    }
    // ... repeat for all handlers
}
```

Three handler sets are maintained:
- `runtime_internal_handlers`: Extracted from compiled runtime
- `default_handlers`: User-set defaults via `set_default_handlers()`
- `active_handlers`: `runtime_internal_handlers` merged with `default_handlers`

**Sources:** [src/JITModule.cpp:607-647](), [src/JITModule.cpp:649-741]()

### CUDA Context Management

Special handling for CUDA contexts ensures only one context is created even when both CUDA and CUDADebug modules are loaded:

```mermaid
graph TD
    FIRST[First CUDA module compiled]
    FIRST --> HOOK[Hook acquire/release/get_stream]
    HOOK --> STORE[Store in runtime_internal_handlers]
    
    SECOND[Second CUDA module compiled]
    SECOND --> CHECK{handlers already set?}
    CHECK --> |yes| DEPON[Add dependency on first module]
    CHECK --> |no| SETHOOK[Hook handlers]
```

The first CUDA-related module (either CUDA or CUDADebug) hooks the context handlers. The second declares a dependency on the first to ensure proper destruction order.

**Sources:** [src/JITModule.cpp:984-1003]()

---

## Execution

### Function Entry Points

Each JIT module provides two entry points:

```mermaid
graph LR
    MODULE[JITModule]
    
    MODULE --> MAIN["entrypoint<br/>int (*pipeline)(args...)"]
    MODULE --> ARGV["argv_entrypoint<br/>int (*pipeline_argv)(const void*const*)"]
    
    USER1[Direct call with typed args]
    USER1 --> MAIN
    
    USER2[Call via void* array]
    USER2 --> ARGV
    
    ARGV --> |unpacks| MAIN
```

**Entry Point Types:**

| Entry Point | Signature | Usage |
|-------------|-----------|-------|
| `entrypoint` | Function-specific signature | Type-safe calls with known argument types |
| `argv_entrypoint` | `int (*)(const void*const*)` | Dynamic calls with runtime-determined args |

The argv wrapper is generated by the code generator and unpacks the `void**` array into the actual function arguments.

**Sources:** [src/JITModule.cpp:431-436](), [src/JITModule.h:189-213]()

### JITUserContext and Error Handling

Pipeline execution can customize runtime behavior per-call:

```cpp
struct JITUserContext {
    Internal::JITErrorBuffer *error_buffer{nullptr};
    JITHandlers handlers;
};
```

The `JITFuncCallContext` helper manages setup and teardown:

```mermaid
graph TD
    SETUP[JITFuncCallContext constructor]
    SETUP --> ERRBUF[Initialize error_buffer]
    SETUP --> MERGEHAND[Merge pipeline handlers with context]
    SETUP --> POPULATE[JITSharedRuntime::populate_jit_handlers]
    
    CALL[Execute pipeline]
    CALL --> CHECK{exit_status != 0?}
    
    CHECK --> |yes| FINALIZE[finalize with error]
    CHECK --> |no| FINOK[finalize success]
    
    FINALIZE --> ERRMSG[Collect error_buffer contents]
    FINALIZE --> THROW[Throw or report error]
```

**Sources:** [src/JITModule.h:133-139](), [src/JITModule.cpp:1093-1112]()

### Destructor Execution

Module cleanup runs destructors in reverse construction order:

```cpp
~JITModuleContents() {
    if (JIT != nullptr) {
        auto err = dtorRunner->run();
        internal_assert(!err) << llvm::toString(std::move(err)) << "\n";
    }
}
```

The `CtorDtorRunner` extracted from the LLVM module during compilation ensures proper cleanup of static/global state.

**Sources:** [src/JITModule.cpp:180-185](), [src/JITModule.cpp:386-392]()

### Utility Functions

JIT modules expose several utility methods for runtime configuration:

| Method | Purpose | Delegates To |
|--------|---------|--------------|
| `memoization_cache_set_size()` | Set memoization cache size | `halide_memoization_cache_set_size` |
| `memoization_cache_evict()` | Evict cached results | `halide_memoization_cache_evict` |
| `reuse_device_allocations()` | Enable/disable device allocation pooling | `halide_reuse_device_allocations` |
| `get_num_threads()` | Query thread pool size | `halide_get_num_threads` |
| `set_num_threads()` | Configure thread pool | `halide_set_num_threads` |

These methods look up the corresponding runtime function in the exports map and invoke it.

**Sources:** [src/JITModule.cpp:554-594]()

---

# Page: AOT Compilation and Packaging

# AOT Compilation and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Generator.cpp](src/Generator.cpp)
- [src/Generator.h](src/Generator.h)
- [src/JITModule.cpp](src/JITModule.cpp)
- [src/JITModule.h](src/JITModule.h)
- [src/LLVM_Headers.h](src/LLVM_Headers.h)
- [src/LLVM_Output.cpp](src/LLVM_Output.cpp)
- [src/LLVM_Output.h](src/LLVM_Output.h)
- [src/Module.cpp](src/Module.cpp)
- [src/Module.h](src/Module.h)
- [test/generator/metadata_tester_aottest.cpp](test/generator/metadata_tester_aottest.cpp)
- [test/generator/metadata_tester_generator.cpp](test/generator/metadata_tester_generator.cpp)
- [test/generator/stubtest_aottest.cpp](test/generator/stubtest_aottest.cpp)
- [test/generator/stubtest_generator.cpp](test/generator/stubtest_generator.cpp)
- [test/generator/stubtest_jittest.cpp](test/generator/stubtest_jittest.cpp)
- [test/generator/stubuser_aottest.cpp](test/generator/stubuser_aottest.cpp)
- [test/generator/stubuser_generator.cpp](test/generator/stubuser_generator.cpp)

</details>



## Purpose and Scope

This document describes Halide's ahead-of-time (AOT) compilation infrastructure, which transforms Halide pipelines into standalone artifacts (object files, static libraries, headers, etc.) that can be linked with application code. AOT compilation produces self-contained code without requiring the Halide compiler at runtime.

For JIT compilation that executes code dynamically at runtime, see [JIT Compilation System](#8.1). For the Generator framework that orchestrates AOT builds, see [Generator Framework](#3.3).

## AOT vs JIT Compilation Paths

The key distinction between AOT and JIT compilation in Halide:

```mermaid
graph TB
    Pipeline["Halide Pipeline<br/>(Func definitions)"]
    
    Pipeline --> JIT["JIT Path<br/>Pipeline::realize()"]
    Pipeline --> AOT["AOT Path<br/>Module::compile()"]
    
    JIT --> JITComp["LLVM ORC JIT<br/>Dynamic compilation"]
    JITComp --> JITExec["Immediate execution<br/>in current process"]
    
    AOT --> ModuleComp["Module::compile()<br/>Static compilation"]
    ModuleComp --> Artifacts["Build artifacts<br/>.o, .a, .h files"]
    Artifacts --> Link["Link with application"]
    Link --> Deploy["Deploy executable"]
    
    style JIT fill:#f9f9f9
    style AOT fill:#f9f9f9
```

**Sources:** [src/Module.cpp:562-683](), [src/JITModule.cpp:285-296]()

## Module::compile() API

The `Module::compile()` method is the central entry point for AOT compilation. It accepts a map specifying which output file types to generate and their destination paths.

### Core Method Signature

```cpp
void Module::compile(const std::map<OutputFileType, std::string> &output_files) const;
```

The method performs several key operations:

1. **Validation** - Ensures output file paths are valid
2. **Submodule Resolution** - Recursively compiles nested modules (e.g., for Hexagon offload) via `resolve_submodules()`
3. **LLVM Module Generation** - Converts Halide IR to LLVM IR using `compile_module_to_llvm_module()`
4. **Output Generation** - Emits requested file formats via backend-specific functions

**Sources:** [src/Module.cpp:562-683](), [src/Module.h:142-224]()

## Output File Types

Halide supports a comprehensive set of output formats defined in the `OutputFileType` enum:

| Output Type | Extension | Description | Multi-target |
|-------------|-----------|-------------|--------------|
| `object` | `.o` / `.obj` | Native object file | Yes |
| `static_library` | `.a` / `.lib` | Archive of object files | No |
| `assembly` | `.s` | Native assembly code | Yes |
| `bitcode` | `.bc` | LLVM bitcode | Yes |
| `llvm_assembly` | `.ll` | LLVM IR in text format | Yes |
| `c_header` | `.h` | C/C++ function declarations | No |
| `c_source` | `.halide_generated.cpp` | C++ implementation | No |
| `cpp_stub` | `.stub.h` | C++ Generator stub for JIT | No |
| `registration` | `.registration.cpp` | Auto-registration code | No |
| `schedule` | `.schedule.h` | Auto-scheduler generated schedule | No |
| `stmt` | `.stmt` | Halide IR text dump | Yes |
| `stmt_html` | `.stmt.html` | Halide IR with assembly interleaved | Yes |
| `python_extension` | `.py.cpp` | Python binding source | No |
| `pytorch_wrapper` | `.pytorch.h` | PyTorch integration header | No |
| `compiler_log` | `.halide_compiler_log` | Compilation metrics | No |
| `hlpipe` | `.hlpipe` | Serialized pipeline representation | No |

The "Multi-target" column indicates whether separate files are generated per target when compiling for multiple targets (e.g., `compile_to_multitarget()`).

**Sources:** [src/Module.h:26-48](), [src/Module.cpp:30-59]()

## Compilation Pipeline Flow

```mermaid
graph TD
    Start["Module::compile()<br/>std::map&lt;OutputFileType, string&gt;"]
    
    Start --> Validate["validate_outputs()<br/>Check paths non-empty"]
    Validate --> CheckSub{"Has submodules?<br/>!submodules().empty()"}
    
    CheckSub -->|Yes| Resolve["resolve_submodules()<br/>Recursively compile nested modules"]
    Resolve --> RecurseCompile["Recursive call:<br/>Module::compile()"]
    
    CheckSub -->|No| ToLLVM["compile_module_to_llvm_module()<br/>Halide IR → LLVM Module"]
    
    ToLLVM --> Outputs{"Output Type?"}
    
    Outputs -->|object| ObjPath["compile_llvm_module_to_object()<br/>LLVM → native .o/.obj"]
    Outputs -->|assembly| AsmPath["compile_llvm_module_to_assembly()<br/>LLVM → .s"]
    Outputs -->|bitcode| BCPath["compile_llvm_module_to_llvm_bitcode()<br/>LLVM → .bc"]
    Outputs -->|llvm_assembly| LLPath["compile_llvm_module_to_llvm_assembly()<br/>LLVM → .ll"]
    Outputs -->|static_library| LibPath["Create temp .o files<br/>+ create_static_library()"]
    Outputs -->|c_header| HdrPath["emit_halide_header()<br/>Generate C declarations"]
    Outputs -->|registration| RegPath["emit_registration()<br/>Auto-registration code"]
    Outputs -->|cpp_stub| StubPath["StubEmitter::emit()<br/>Generate stub header"]
    
    ObjPath --> Done["Write output files"]
    AsmPath --> Done
    BCPath --> Done
    LLPath --> Done
    LibPath --> Done
    HdrPath --> Done
    RegPath --> Done
    StubPath --> Done
    RecurseCompile --> End
    Done --> End["Return"]
```

**Sources:** [src/Module.cpp:562-683]()

### Key Implementation Details

The compilation process handles several special cases:

1. **Temporary Assembly for HTML Output** - When generating `stmt_html`, assembly is needed but may not be explicitly requested. The system creates a temporary assembly file automatically [src/Module.cpp:585-607]().

2. **Static Library Generation** - Requires creating temporary object files, then packaging them via `create_static_library()` [src/Module.cpp:626-649]().

3. **Submodule Resolution** - Nested modules (e.g., Hexagon device code) are compiled to buffers and embedded in the parent module [src/Module.cpp:518-542]().

**Sources:** [src/Module.cpp:562-683]()

## LLVM Output Functions

The actual code generation from LLVM IR to various formats is handled by specialized functions in `LLVM_Output.cpp`:

```mermaid
graph LR
    LLVMModule["llvm::Module<br/>(in memory)"]
    
    LLVMModule --> Obj["compile_llvm_module_to_object()"]
    LLVMModule --> Asm["compile_llvm_module_to_assembly()"]
    LLVMModule --> BC["compile_llvm_module_to_llvm_bitcode()"]
    LLVMModule --> LL["compile_llvm_module_to_llvm_assembly()"]
    
    Obj --> ObjFile[".o / .obj file<br/>Native object code"]
    Asm --> AsmFile[".s file<br/>Native assembly"]
    BC --> BCFile[".bc file<br/>LLVM bitcode"]
    LL --> LLFile[".ll file<br/>LLVM IR text"]
    
    Obj -.uses.-> EmitFile["emit_file()<br/>+ TargetMachine"]
    Asm -.uses.-> EmitFile
```

### emit_file() Implementation

The `emit_file()` function [src/LLVM_Output.cpp:352-437]() orchestrates native code generation:

1. **Clone Module** - Creates a copy to avoid modifying the original LLVM module
2. **Build Target Machine** - Configures LLVM's `TargetMachine` for the specific architecture
3. **Create Pass Manager** - Sets up optimization and code generation passes
4. **Generate Code** - Uses `TargetMachine::addPassesToEmitFile()` to emit object or assembly

**Sources:** [src/LLVM_Output.cpp:352-437](), [src/LLVM_Output.h:30-46]()

## Static Library Creation

Halide implements custom static library (archive) creation to support both Windows COFF format (`.lib`) and Unix formats (`.a`).

### Archive Format Support

```mermaid
graph TB
    CreateLib["create_static_library()<br/>vector&lt;string&gt; objects, Target, dst"]
    
    CreateLib --> DetectOS{"Target OS?"}
    
    DetectOS -->|Windows| COFF["Archive::write_coff_archive()<br/>COFF .lib format"]
    DetectOS -->|Unix/Other| Unix["llvm::writeArchive()<br/>GNU/BSD .a format"]
    
    COFF --> COFFStruct["COFF Archive Structure"]
    Unix --> UnixStruct["Unix Archive Structure"]
    
    COFFStruct --> SymTab1["Symbol Table 1<br/>Big-endian offsets"]
    SymTab1 --> SymTab2["Symbol Table 2<br/>Little-endian offsets<br/>sorted by name"]
    SymTab2 --> StrTab["String Table '//'<br/>Long filenames"]
    StrTab --> Members["Object Members<br/>Header + .obj data"]
    
    UnixStruct --> UnixSym["Symbol Table<br/>Big-endian"]
    UnixSym --> UnixMem["Object Members<br/>Header + .o data"]
```

**Sources:** [src/LLVM_Output.cpp:26-310](), [src/LLVM_Output.cpp:461-533]()

### COFF Archive Format Implementation

The Windows COFF (`.lib`) archive format is implemented in `Archive::write_coff_archive()` [src/LLVM_Output.cpp:257-306](). The format requires:

1. **Magic Header** - `"!<arch>\x0A"` identifying the file as an archive
2. **First Symbol Table** - Named `"/"` with big-endian 32-bit offsets to members
3. **Second Symbol Table** - Also named `"/"` with little-endian offsets, sorted by symbol name
4. **String Table** - Named `"//"` containing long filenames that don't fit in member headers (16 char limit)
5. **Object Members** - Each with a 60-byte header followed by object file data

Each member header contains (all fields space-padded):

| Field | Size | Description |
|-------|------|-------------|
| Name | 16 | Filename or `/N` (offset into string table) |
| Timestamp | 12 | Set to 0 for deterministic builds |
| UID/GID | 6 each | Set to space for deterministic builds |
| Mode | 8 | Set to 0 for deterministic builds |
| Size | 10 | Size of member data (not including header) |
| Magic | 2 | `"\x60\x0A"` |

**Sources:** [src/LLVM_Output.cpp:28-126](), [src/LLVM_Output.cpp:257-306]()

### Symbol Table Construction

Symbol extraction from object files uses LLVM's `SymbolicFile` API [src/LLVM_Output.cpp:148-200]():

```cpp
// Extract symbols from each object file member
for (const auto &member : members) {
    llvm::object::SymbolicFile &obj = /* ... */;
    for (const auto &sym : obj.symbols()) {
        auto flags = sym.getFlags();
        // Include only global, defined, non-weak symbols
        if ((flags & SF_Global) && !(flags & SF_Undefined) && !(flags & SF_Weak)) {
            // Add to symbol table
        }
    }
}
```

**Sources:** [src/LLVM_Output.cpp:148-200]()

## Generator Integration

The Generator framework provides higher-level AOT compilation orchestration through `generate_filter_main()`:

### Command-Line AOT Tool Flow

```mermaid
graph TD
    CLI["generate_filter_main()<br/>int argc, char **argv"]
    
    CLI --> ParseArgs["Parse arguments<br/>-g, -f, -o, -e, -n, etc."]
    ParseArgs --> ParseParams["Parse generator_params<br/>target=, param=value"]
    
    ParseParams --> CreateGen["Create Generator instance<br/>GeneratorFactoryProvider"]
    CreateGen --> SetParams["Set GeneratorParams<br/>set_generatorparam_value()"]
    
    SetParams --> BindInputs["Bind inputs<br/>bind_input()"]
    BindInputs --> BuildPipe["Build pipeline<br/>build_pipeline()"]
    
    BuildPipe --> Lower["Lower to Module<br/>build_module()"]
    Lower --> Compile["Module::compile()<br/>to output_files"]
    
    Compile --> MultiOut{"Multiple outputs?"}
    MultiOut -->|Yes| StdOut["Log file paths to stdout"]
    MultiOut -->|No| Silent["Silent completion"]
    
    StdOut --> Exit["Return 0"]
    Silent --> Exit
```

**Sources:** [src/Generator.cpp:649-1001]()

### Output File Specification

The `-e` flag accepts a comma-separated list of output types. Default is `"c_header,registration,static_library"` [src/Generator.cpp:792-794]():

```bash
# Generate object file only
./my_generator -g my_gen -o output target=host -e object

# Generate static library with header
./my_generator -g my_gen -o output target=host -e static_library,c_header

# Generate all debugging outputs
./my_generator -g my_gen -o output target=host -e assembly,stmt,stmt_html
```

Legacy aliases are supported for backward compatibility [src/Generator.cpp:811-818]():
- `"cpp"` → `c_source`
- `"h"` → `c_header`
- `"o"` → `object`
- `"html"` → `stmt_html`

**Sources:** [src/Generator.cpp:786-828]()

## Multi-Target Compilation

When compiling for multiple targets (e.g., CPU feature variants), Halide uses `compile_multitarget()` [src/Module.cpp:684-831]():

### Multi-Target Output Strategy

```mermaid
graph TB
    MultiTarget["compile_multitarget()<br/>vector&lt;Target&gt; targets"]
    
    MultiTarget --> Subtargets{"For each<br/>target+suffix"}
    Subtargets --> CheckMulti{"is_multi<br/>for output type?"}
    
    CheckMulti -->|Yes| PerTarget["Generate per-target file<br/>filename + suffix + ext"]
    CheckMulti -->|No| SharedFile["Generate once<br/>filename + ext"]
    
    PerTarget --> Dispatch["Output with dispatch<br/>runtime_feature_select()"]
    SharedFile --> Combined["Combined metadata<br/>single header/registration"]
    
    Dispatch --> Link["Link all .o files<br/>into application"]
    Combined --> Link
    
    Link --> Runtime["Runtime CPU detection<br/>selects best variant"]
```

For example, compiling with targets `["x86-64", "x86-64-avx2", "x86-64-avx512"]`:

- **Multi-target outputs** (object, assembly, bitcode, etc.): 
  - `output.o`, `output-x86-64-avx2.o`, `output-x86-64-avx512.o`
  
- **Single-target outputs** (c_header, registration, static_library):
  - `output.h`, `output.registration.cpp`, `output.a` (contains all object files)

The generated dispatch code uses `halide_can_use_target_features()` to select the best implementation at runtime [src/Module.cpp:725-780]().

**Sources:** [src/Module.cpp:684-831]()

## Registration Files

AOT-compiled filters can auto-register themselves using registration files generated with `OutputFileType::registration`.

### Registration Mechanism

The registration file creates a static initializer that calls `halide_register_argv_and_metadata()` [src/Module.cpp:152-233]():

```cpp
// Generated registration code structure
extern "C" {
    int my_filter_argv(void **args);
    const struct halide_filter_metadata_t *my_filter_metadata();
}

namespace halide_nsreg_my_filter {
namespace {
    struct Registerer {
        Registerer() {
            halide_register_argv_and_metadata(
                ::my_filter_argv, 
                ::my_filter_metadata(), 
                nullptr  // or HALIDE_REGISTER_EXTRA_KEY_VALUE_PAIRS_FUNC()
            );
        }
    };
    static Registerer registerer;  // Runs before main()
}
}
```

Registration files must be linked with `--whole-archive` (Linux), `-force_load` (macOS), or `/WHOLEARCHIVE` (Windows) to prevent dead-code elimination [src/Module.cpp:154-163]().

**Sources:** [src/Module.cpp:152-233]()

## Packaging for Distribution

### Typical AOT Build Output

For a generator named `my_filter` targeting `host`:

```
my_filter.h                    # C header with function declarations
my_filter.a                    # Static library with code
my_filter.registration.cpp     # Auto-registration code (optional)
my_filter.function_info.h      # Argument metadata (optional)
my_filter.stub.h              # C++ stub for JIT usage (optional)
```

### Linking with Application Code

```cpp
// Application code
#include "my_filter.h"
#include "HalideRuntime.h"
#include "HalideBuffer.h"

int main() {
    Halide::Runtime::Buffer<uint8_t, 2> input(640, 480);
    Halide::Runtime::Buffer<uint8_t, 2> output(640, 480);
    
    // Call AOT-compiled function
    int result = my_filter(input, output);
    return result;
}
```

Compile and link:
```bash
# Compile application
c++ -c app.cpp -I/path/to/halide/include -o app.o

# Link with Halide filter
c++ app.o my_filter.a -lpthread -ldl -o app
```

**Sources:** [test/generator/stubtest_aottest.cpp:1-104](), [test/generator/metadata_tester_aottest.cpp:1-607]()

## Key Data Structures

### Module Class

The `Module` class encapsulates all information needed for compilation [src/Module.h:142-224]():

```cpp
class Module {
    std::string name;                          // Module name
    Target target;                             // Compilation target
    std::vector<Buffer<>> buffers;            // Embedded constant buffers
    std::vector<Internal::LoweredFunc> functions;  // Lowered functions
    std::vector<Module> submodules;           // Nested modules (e.g., GPU kernels)
    MetadataNameMap metadata_name_map;        // Name remapping for metadata
    
public:
    void compile(const std::map<OutputFileType, std::string> &output_files) const;
    Buffer<uint8_t> compile_to_buffer() const;  // For submodule embedding
    Module resolve_submodules() const;
};
```

### OutputInfo Structure

Each `OutputFileType` has associated metadata [src/Module.cpp:30-59]():

```cpp
struct OutputInfo {
    std::string name;       // Human-readable name
    std::string extension;  // File extension (.o, .a, .h, etc.)
    bool is_multi;         // Generate per-target files in multitarget mode?
};

std::map<OutputFileType, const OutputInfo> get_output_info(const Target &target);
```

**Sources:** [src/Module.h:142-224](), [src/Module.cpp:30-59]()

## Error Handling and Validation

The compilation pipeline validates outputs and provides detailed error messages:

1. **Empty Path Detection** - All output paths must be non-empty [src/Module.cpp:140-146]()
2. **Submodule Recursion Limit** - Prevents infinite recursion in nested modules
3. **LLVM Errors** - Propagates LLVM compilation failures with context
4. **Archive Creation Failures** - Detailed messages for symbol extraction or file I/O errors

**Sources:** [src/Module.cpp:140-146](), [src/LLVM_Output.cpp:154-158]()

## Performance Considerations

### Compilation Time Optimizations

- **Parallel Compilation** - Multi-target builds can compile targets in parallel using `std::future` [src/Module.cpp:694-831]()
- **Module Cloning** - Uses bitcode serialization instead of LLVM's CloneModule to avoid debug info issues [src/LLVM_Output.cpp:330-350]()
- **Deterministic Archives** - Setting timestamps/UIDs to zero avoids cache invalidation [src/LLVM_Output.cpp:80-84]()

### Build System Integration

CMake integration via `add_halide_library()` automatically:
- Invokes the generator with appropriate flags
- Handles multi-target compilation
- Links registration files with correct flags
- Installs headers and libraries

**Sources:** [src/Module.cpp:694-831](), [src/LLVM_Output.cpp:330-350]()

---

# Page: Hexagon DSP Integration

# Hexagon DSP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexagonOffload.cpp](src/HexagonOffload.cpp)
- [src/runtime/HalideRuntimeHexagonHost.h](src/runtime/HalideRuntimeHexagonHost.h)
- [src/runtime/errors.cpp](src/runtime/errors.cpp)
- [src/runtime/hexagon_host.cpp](src/runtime/hexagon_host.cpp)
- [src/runtime/hexagon_remote/Makefile](src/runtime/hexagon_remote/Makefile)
- [src/runtime/hexagon_remote/bin/arm-32-android/libhalide_hexagon_host.so](src/runtime/hexagon_remote/bin/arm-32-android/libhalide_hexagon_host.so)
- [src/runtime/hexagon_remote/bin/arm-64-android/libhalide_hexagon_host.so](src/runtime/hexagon_remote/bin/arm-64-android/libhalide_hexagon_host.so)
- [src/runtime/hexagon_remote/bin/host/libhalide_hexagon_host.so](src/runtime/hexagon_remote/bin/host/libhalide_hexagon_host.so)
- [src/runtime/hexagon_remote/bin/src/halide_hexagon_remote.h](src/runtime/hexagon_remote/bin/src/halide_hexagon_remote.h)
- [src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_skel.c](src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_skel.c)
- [src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_stub.c](src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_stub.c)
- [src/runtime/hexagon_remote/halide_hexagon_remote.idl](src/runtime/hexagon_remote/halide_hexagon_remote.idl)
- [src/runtime/hexagon_remote/sim_host.cpp](src/runtime/hexagon_remote/sim_host.cpp)
- [src/runtime/runtime_api.cpp](src/runtime/runtime_api.cpp)

</details>



## Purpose and Scope

This document describes Halide's support for offloading computation to Qualcomm Hexagon Digital Signal Processors (DSPs). The Hexagon integration enables pipelines to execute on specialized DSP hardware using HVX (Hexagon Vector eXtensions) for high-performance image processing.

The system consists of two major components:
1. **Compilation infrastructure** that transforms Halide IR into Hexagon-executable code and packages it for remote execution
2. **Runtime system** that manages communication between the host CPU and the Hexagon DSP via FastRPC or simulator

For general device interface abstractions, see [Device Interface Abstraction](#7.2). For HVX-specific code generation, see [CPU Architecture Backends](#6.2).

Sources: [src/HexagonOffload.cpp:1-1500](), [src/runtime/hexagon_host.cpp:1-800]()

---

## System Architecture

The Hexagon integration operates as a host-device architecture where the host CPU coordinates with the Hexagon DSP coprocessor. Halide code marked with `DeviceAPI::Hexagon` is automatically offloaded to the DSP.

### High-Level Flow

```mermaid
graph TB
    subgraph "Compilation Time"
        IR["Halide IR with<br/>DeviceAPI::Hexagon loops"]
        INJECT["inject_hexagon_rpc pass<br/>(InjectHexagonRpc)"]
        HOSTIR["Host IR with<br/>RPC calls"]
        DEVICEIR["Device IR<br/>(Hexagon functions)"]
        CODEGEN["CodeGen_Hexagon<br/>HVX code generation"]
        LINK["HexagonLinker<br/>ELF shared object"]
        
        IR --> INJECT
        INJECT --> HOSTIR
        INJECT --> DEVICEIR
        DEVICEIR --> CODEGEN
        CODEGEN --> LINK
    end
    
    subgraph "Runtime"
        HOSTRT["halide_hexagon_host<br/>Host Runtime"]
        FASTRPC["FastRPC or<br/>Simulator"]
        DSP["Hexagon DSP<br/>QuRT OS"]
        
        HOSTIR -.uses.-> HOSTRT
        LINK -.loaded by.-> DSP
        HOSTRT --> FASTRPC
        FASTRPC --> DSP
    end
    
    style INJECT fill:#f9f9f9
    style CODEGEN fill:#f9f9f9
    style LINK fill:#f9f9f9
    style FASTRPC fill:#f9f9f9
```

**Compilation flow**: The `inject_hexagon_rpc` pass splits Hexagon device loops from the main computation. Device code is compiled to HVX assembly and linked into an ELF shared object. Host code contains RPC stubs that invoke the device functions.

**Runtime flow**: The host runtime loads the shared object onto the DSP and executes device functions via FastRPC (on hardware) or the simulator (for development/testing).

Sources: [src/HexagonOffload.cpp:699-934](), [src/runtime/hexagon_host.cpp:261-350]()

---

## Compilation Pipeline

### The inject_hexagon_rpc Pass

The `InjectHexagonRpc` IR mutator transforms loops marked with `DeviceAPI::Hexagon` into RPC calls to the DSP. This pass is invoked during the lowering pipeline.

```mermaid
graph TB
    LOOP["For loop with<br/>DeviceAPI::Hexagon"]
    CLOSURE["Build Closure<br/>capture buffers and scalars"]
    PARAMS["Separate parameters<br/>input/output buffers<br/>scalars"]
    SCALARBUF["Pack scalars into<br/>scalar_indices buffer"]
    DEVICEFUNC["Create LoweredFunc<br/>with _argv signature"]
    RPCCALL["Generate halide_hexagon_run<br/>RPC call"]
    
    LOOP --> CLOSURE
    CLOSURE --> PARAMS
    PARAMS --> SCALARBUF
    SCALARBUF --> DEVICEFUNC
    DEVICEFUNC --> RPCCALL
    
    style CLOSURE fill:#f9f9f9
    style DEVICEFUNC fill:#f9f9f9
```

**Key steps**:

1. **Closure construction** ([src/HexagonOffload.cpp:756-763]()): Identifies all buffers and scalars referenced by the device loop
2. **Scalar packing** ([src/HexagonOffload.cpp:777-803]()): Groups scalar parameters (typically buffer indices) into a single `scalar_indices` buffer to avoid excessive parameter counts
3. **Function generation** ([src/HexagonOffload.cpp:861]()): Creates a `LoweredFunc` with `LinkageType::ExternalPlusArgv` that will be compiled for Hexagon
4. **RPC stub generation** ([src/HexagonOffload.cpp:863-933]()): Replaces the device loop with a call to `halide_hexagon_run`

The generated RPC call passes:
- Module state pointer
- Function name (prefixed with `offload_rpc.`)
- State variable for the function handle
- Arrays of buffer pointers, sizes, and flags (read/write)

Sources: [src/HexagonOffload.cpp:699-934]()

### Hexagon Linker

The `HexagonLinker` class creates position-independent ELF shared objects for loading onto the DSP. It implements the `Linker` interface for Hexagon-specific ELF operations.

```mermaid
graph LR
    OBJ["Object code<br/>(from CodeGen_Hexagon)"]
    LINKER["HexagonLinker"]
    RELOC["Relocation processing<br/>R_HEX_* types"]
    GOT["Global Offset Table<br/>(GOT)"]
    PLT["Procedure Linkage Table<br/>(PLT)"]
    ELF["PIC ELF shared object<br/>.so file"]
    
    OBJ --> LINKER
    LINKER --> RELOC
    RELOC --> GOT
    RELOC --> PLT
    GOT --> ELF
    PLT --> ELF
    
    style RELOC fill:#f9f9f9
```

**Relocation types supported** ([src/HexagonOffload.cpp:424-542]()):
- PC-relative branches: `R_HEX_B22_PCREL`, `R_HEX_B15_PCREL`, `R_HEX_B13_PCREL`, etc.
- GOT accesses: `R_HEX_GOT_32_6_X`, `R_HEX_GOT_16_X`, `R_HEX_GOT_11_X`
- Extended immediates: `R_HEX_B32_PCREL_X`, `R_HEX_6_PCREL_X`

**Key methods**:
- `get_machine()` ([src/HexagonOffload.cpp:567-569]()): Returns `EM_HEXAGON` (164)
- `get_flags()` ([src/HexagonOffload.cpp:570-572]()): Returns Hexagon version flags (V62/V65/V66/V68)
- `relocate()` ([src/HexagonOffload.cpp:643-652]()): Performs relocations using `do_relocation()`
- `add_plt_entry()` ([src/HexagonOffload.cpp:600-641]()): Creates PLT stubs for function calls

The linker generates position-independent code by converting absolute relocations to GOT/PLT-relative forms.

Sources: [src/HexagonOffload.cpp:551-653](), [src/HexagonOffload.cpp:152-549]()

### Module Initialization

At runtime initialization, the compiled modules are loaded onto the DSP:

```mermaid
graph TB
    INIT["halide_hexagon_initialize_kernels"]
    RUNTIME["Load shared runtime<br/>libhalide_shared_runtime.so"]
    MODULE["Load pipeline module<br/>libhalide_kernels*.so"]
    STATE["module_state structure<br/>linked list"]
    REMOTEINIT["remote_load_library<br/>FastRPC call"]
    
    INIT --> RUNTIME
    RUNTIME --> REMOTEINIT
    INIT --> MODULE
    MODULE --> REMOTEINIT
    REMOTEINIT --> STATE
    
    style REMOTEINIT fill:#f9f9f9
```

The initialization ([src/runtime/hexagon_host.cpp:261-350]()) performs:
1. **Runtime initialization** ([src/runtime/hexagon_host.cpp:134-213]()): Loads `libhalide_hexagon_host.so` and resolves RPC symbols
2. **Shared runtime loading** ([src/runtime/hexagon_host.cpp:290-309]()): Loads the Halide runtime library once, shared across all pipelines
3. **Pipeline loading** ([src/runtime/hexagon_host.cpp:322-342]()): Loads pipeline-specific code and stores the handle in a `module_state` linked list

Sources: [src/runtime/hexagon_host.cpp:261-350](), [src/HexagonOffload.cpp:941-957]()

---

## Runtime System Architecture

### Host Runtime Components

The Hexagon host runtime (`hexagon_host.cpp`) implements the device interface and manages DSP communication.

```mermaid
graph TB
    subgraph "Host API Layer"
        DEVINTF["hexagon_device_interface<br/>halide_device_interface_t"]
        MALLOC["halide_hexagon_device_malloc"]
        FREE["halide_hexagon_device_free"]
        COPY["halide_hexagon_copy_to_device/host"]
        RUN["halide_hexagon_run"]
        INIT["halide_hexagon_initialize_kernels"]
    end
    
    subgraph "RPC Layer"
        LOADLIB["remote_load_library"]
        GETSYM["remote_get_symbol"]
        REMOTERUN["remote_run"]
        RELEASELIB["remote_release_library"]
    end
    
    subgraph "Memory Management"
        IONALLOC["ION allocation<br/>host_malloc (>4KB)"]
        HEAPALLOC["Heap allocation<br/>halide_malloc (<4KB)"]
        HANDLE["ion_device_handle<br/>{buffer, size}"]
    end
    
    DEVINTF --> MALLOC
    DEVINTF --> FREE
    DEVINTF --> COPY
    DEVINTF --> RUN
    
    MALLOC --> IONALLOC
    MALLOC --> HEAPALLOC
    IONALLOC --> HANDLE
    HEAPALLOC --> HANDLE
    
    INIT --> LOADLIB
    RUN --> GETSYM
    RUN --> REMOTERUN
    
    style DEVINTF fill:#f9f9f9
    style IONALLOC fill:#f9f9f9
```

**Key runtime functions**:

| Function | Purpose | File Reference |
|----------|---------|----------------|
| `halide_hexagon_device_malloc` | Allocates ION or heap memory | [src/runtime/hexagon_host.cpp:565-641]() |
| `halide_hexagon_device_free` | Frees device memory | [src/runtime/hexagon_host.cpp:643-677]() |
| `halide_hexagon_copy_to_device` | Copies host → device | [src/runtime/hexagon_host.cpp:679-706]() |
| `halide_hexagon_copy_to_host` | Copies device → host | [src/runtime/hexagon_host.cpp:708-730]() |
| `halide_hexagon_run` | Executes pipeline on DSP | [src/runtime/hexagon_host.cpp:401-521]() |

Sources: [src/runtime/hexagon_host.cpp:565-730]()

### ION Buffer Management

Halide uses ION buffers for zero-copy data sharing between the host and DSP. Buffers larger than 4KB use ION; smaller buffers use regular heap allocation.

```mermaid
graph TB
    SIZE{"Buffer size >= 4KB?"}
    ION["host_malloc<br/>ION allocation"]
    HEAP["halide_malloc<br/>Heap allocation"]
    ZEROCOPY["Zero-copy<br/>host == device ptr"]
    WITHCOPY["With copy<br/>host != device ptr"]
    WRAP["halide_hexagon_wrap_device_handle<br/>ion_device_handle"]
    
    SIZE -->|Yes| ION
    SIZE -->|No| HEAP
    ION --> ZEROCOPY
    HEAP --> WITHCOPY
    ZEROCOPY --> WRAP
    WITHCOPY --> WRAP
    
    style ION fill:#f9f9f9
    style ZEROCOPY fill:#f9f9f9
```

**ION allocation** ([src/runtime/hexagon_host.cpp:599-616]()):
- Calls `host_malloc()` from `libhalide_hexagon_host.so`
- Allocates physically contiguous memory accessible by both CPU and DSP
- If `buf->host` is NULL, sets it to the ION buffer pointer for zero-copy

**Heap allocation** ([src/runtime/hexagon_host.cpp:608-616]()):
- Uses standard `halide_malloc()` for small buffers
- Requires explicit copy operations

The `ion_device_handle` structure ([src/runtime/hexagon_host.cpp:13-16]()) wraps the buffer pointer and size, stored in the `halide_buffer_t.device` field.

Sources: [src/runtime/hexagon_host.cpp:565-641](), [src/runtime/hexagon_host.cpp:13-16]()

### FastRPC Communication

FastRPC is Qualcomm's RPC mechanism for host-DSP communication. It provides low-latency function calls across the boundary.

```mermaid
graph LR
    HOST["Host process"]
    STUB["RPC stub functions<br/>halide_hexagon_remote_*"]
    ADSPRPC["/dev/adsprpc-smd<br/>or cdsprpc/adsprpc"]
    KERNEL["Linux kernel<br/>FastRPC driver"]
    QURT["QuRT OS<br/>on Hexagon DSP"]
    SKEL["RPC skeleton<br/>libhalide_hexagon_remote_skel.so"]
    IMPL["Implementation<br/>halide_remote.cpp"]
    
    HOST --> STUB
    STUB --> ADSPRPC
    ADSPRPC --> KERNEL
    KERNEL --> QURT
    QURT --> SKEL
    SKEL --> IMPL
    
    style ADSPRPC fill:#f9f9f9
    style SKEL fill:#f9f9f9
```

**RPC interface** (defined in [src/runtime/hexagon_remote/halide_hexagon_remote.idl:1-53]()):

| RPC Method | Purpose |
|------------|---------|
| `load_library` | Load shared object onto DSP |
| `get_symbol_v4` | Resolve function symbol |
| `run_v2` | Execute pipeline with buffers and scalars |
| `release_library` | Unload shared object |
| `power_hvx_on/off` | Control HVX power state |
| `poll_log` | Retrieve log messages from DSP |

The IDL is compiled by `qaic` ([src/runtime/hexagon_remote/Makefile:38]()) into:
- **Stub** ([src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_stub.c:1-1000]()): Host-side marshaling code
- **Skeleton** ([src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_skel.c:1-1000]()): DSP-side unmarshaling code

Sources: [src/runtime/hexagon_remote/halide_hexagon_remote.idl:1-53](), [src/runtime/hexagon_host.cpp:1-250]()

### Argument Marshaling

When calling `halide_hexagon_run`, arguments are marshaled into the FastRPC protocol:

```mermaid
graph TB
    ARGS["Pipeline arguments"]
    BUFFERS["Buffer arguments<br/>(device, host) pairs"]
    SCALARS["Scalar arguments<br/>packed in array"]
    MAPARGS["map_arguments<br/>separate by flag"]
    INPUTBUF["input_buffers<br/>(flag & 0x1)"]
    OUTPUTBUF["output_buffers<br/>(flag & 0x2)"]
    INPUTSCALAR["input_scalars<br/>(flag == 0)"]
    REMOTEBUF["remote_buffer array"]
    FASTRPC["remote_run<br/>FastRPC call"]
    
    ARGS --> BUFFERS
    ARGS --> SCALARS
    BUFFERS --> MAPARGS
    SCALARS --> MAPARGS
    MAPARGS --> INPUTBUF
    MAPARGS --> OUTPUTBUF
    MAPARGS --> INPUTSCALAR
    INPUTBUF --> REMOTEBUF
    OUTPUTBUF --> REMOTEBUF
    INPUTSCALAR --> REMOTEBUF
    REMOTEBUF --> FASTRPC
    
    style MAPARGS fill:#f9f9f9
```

**Argument mapping** ([src/runtime/hexagon_host.cpp:361-397]()):
- Buffers are passed as `hexagon_device_pointer` structs containing `{dev, host}` fields
- Flags indicate buffer direction: bit 0 = read, bit 1 = write
- Scalars have both bits clear (flag = 0)

The `map_arguments()` function ([src/runtime/hexagon_host.cpp:361-397]()) filters arguments by flag and constructs `remote_buffer` arrays for the RPC call.

Sources: [src/runtime/hexagon_host.cpp:361-521]()

---

## Simulator Support

For development and testing without Hexagon hardware, Halide provides a simulator runtime.

### Simulator Architecture

```mermaid
graph TB
    HOSTLIB["libhalide_hexagon_host.so<br/>(simulator build)"]
    WRAPPER["HexagonWrapper C++ API"]
    SIMREMOTE["hexagon_sim_remote<br/>QuRT executable"]
    PROTOCOL["sim_protocol.h<br/>Message passing"]
    MEMORY["Simulated memory<br/>write_memory/read_memory"]
    
    HOSTLIB --> WRAPPER
    WRAPPER --> SIMREMOTE
    SIMREMOTE --> PROTOCOL
    PROTOCOL --> MEMORY
    
    style WRAPPER fill:#f9f9f9
    style PROTOCOL fill:#f9f9f9
```

**Components**:
1. **sim_host.cpp** ([src/runtime/hexagon_remote/sim_host.cpp:1-500]()): Host-side simulator interface
2. **sim_protocol.h**: Defines message types (LoadLibrary, GetSymbol, Run, etc.)
3. **hexagon_sim_remote**: Runs on the simulator, handles messages

**Simulator initialization** ([src/runtime/hexagon_remote/sim_host.cpp:22-130]()):
- Loads `hexagon_sim_remote` binary from `$HL_HEXAGON_SIM_REMOTE` or working directory
- Configures null pointer behavior, memory fill, timing mode
- Supports tracing via environment variables:
  - `HL_HEXAGON_SIM_MIN_TRACE`: Minimal PC trace
  - `HL_HEXAGON_SIM_TRACE`: Full PC trace
  - `HL_HEXAGON_SIM_MEM_TRACE`: Memory access trace

**Environment variables** ([src/runtime/hexagon_remote/sim_host.cpp:32-113]()):

| Variable | Purpose |
|----------|---------|
| `HL_HEXAGON_SIM_REMOTE` | Path to simulator binary |
| `HL_HEXAGON_MEMFILL` | Memory fill value (default 0x1f) |
| `HL_HEXAGON_TIMING` | Enable timing mode |
| `HL_HEXAGON_SIM_DBG_PORT` | Debugger port number |
| `HL_HEXAGON_PACKET_ANALYZE` | Packet analysis output |

Sources: [src/runtime/hexagon_remote/sim_host.cpp:1-400]()

### Message Protocol

The simulator uses a message-passing protocol for host-simulator communication:

```mermaid
graph LR
    HOST["Host sends message"]
    MSGWRITE["write_memory(rpc_call, msg)"]
    ARGWRITE["write_memory(rpc_arg*, args)"]
    STEP["sim->Step(1000 cycles)"]
    POLL["read_memory(rpc_call, msg)"]
    CHECK{"msg == None?"}
    RETREAD["read_memory(rpc_ret, ret)"]
    RETURN["Return result"]
    
    HOST --> MSGWRITE
    MSGWRITE --> ARGWRITE
    ARGWRITE --> STEP
    STEP --> POLL
    POLL --> CHECK
    CHECK -->|Yes| RETREAD
    CHECK -->|No| STEP
    RETREAD --> RETURN
    
    style STEP fill:#f9f9f9
```

**Message types** (from `sim_protocol.h`):
- `Message::LoadLibrary`: Load shared object
- `Message::GetSymbol`: Resolve symbol
- `Message::Run`: Execute function
- `Message::Alloc/Free`: Memory management
- `Message::Break`: Terminate simulation

The simulator executes in 1000-cycle increments ([src/runtime/hexagon_remote/sim_host.cpp:265-281]()), polling the message status after each step.

Sources: [src/runtime/hexagon_remote/sim_host.cpp:196-285]()

---

## Build System

### Hexagon Remote Build

The Hexagon runtime requires pre-built glue code from the Qualcomm Hexagon SDK. The Makefile builds both host and remote components.

```mermaid
graph TB
    subgraph "Source Files"
        IDL["halide_hexagon_remote.idl"]
        HOSTCPP["android/host_*.cpp"]
        QURTCPP["qurt/*.cpp"]
    end
    
    subgraph "Generated Code"
        QAIC["qaic compiler"]
        STUB["halide_hexagon_remote_stub.c"]
        SKEL["halide_hexagon_remote_skel.c"]
    end
    
    subgraph "Build Products"
        HOSTSO["libhalide_hexagon_host.so<br/>(arm-64/32-android)"]
        SKELSO["libhalide_hexagon_remote_skel.so<br/>(v65)"]
        SIMREMOTE["hexagon_sim_remote<br/>(simulator)"]
    end
    
    IDL --> QAIC
    QAIC --> STUB
    QAIC --> SKEL
    STUB --> HOSTSO
    HOSTCPP --> HOSTSO
    SKEL --> SKELSO
    QURTCPP --> SKELSO
    QURTCPP --> SIMREMOTE
    
    style QAIC fill:#f9f9f9
```

**Makefile targets** ([src/runtime/hexagon_remote/Makefile:84-103]()):

| Target | Description |
|--------|-------------|
| `hosts` | Builds `libhalide_hexagon_host.so` for ARM Android (32/64-bit) |
| `remotes` | Builds `libhalide_hexagon_remote_skel.so` for Hexagon v65 |

**Required environment variables** ([src/runtime/hexagon_remote/Makefile:26-40]()):
- `HEXAGON_SDK_ROOT`: Path to Qualcomm Hexagon SDK
- `HEXAGON_TOOLS_ROOT`: Path to Hexagon compiler tools
- `HEXAGON_QAIC`: Path to qaic IDL compiler
- `ANDROID_NDK_ROOT`: Path to Android NDK

**IDL compilation** ([src/runtime/hexagon_remote/Makefile:105-107]()):
```
$(HEXAGON_QAIC) halide_hexagon_remote.idl -o bin/src/
```

This generates the stub/skeleton C files that marshal/unmarshal RPC arguments.

Sources: [src/runtime/hexagon_remote/Makefile:1-215]()

---

## API Reference

### Public API

The public Hexagon API is defined in `HalideRuntimeHexagonHost.h`:

| Function | Description | Reference |
|----------|-------------|-----------|
| `halide_hexagon_device_interface()` | Returns device interface pointer | [src/runtime/HalideRuntimeHexagonHost.h:23]() |
| `halide_is_hexagon_available()` | Checks if Hexagon runtime is available | [src/runtime/HalideRuntimeHexagonHost.h:27]() |
| `halide_hexagon_wrap_device_handle()` | Wraps existing memory as device buffer | [src/runtime/HalideRuntimeHexagonHost.h:36-37]() |
| `halide_hexagon_detach_device_handle()` | Detaches device handle | [src/runtime/HalideRuntimeHexagonHost.h:46]() |
| `halide_hexagon_get_device_handle()` | Returns device pointer | [src/runtime/HalideRuntimeHexagonHost.h:50]() |
| `halide_hexagon_power_hvx_on/off()` | Controls HVX power | [src/runtime/HalideRuntimeHexagonHost.h:63-64]() |
| `halide_hexagon_set_performance()` | Sets performance parameters | [src/runtime/HalideRuntimeHexagonHost.h:68-70]() |

### Internal API

Internal runtime functions (not part of public API):

| Function | Purpose | Reference |
|----------|---------|-----------|
| `halide_hexagon_initialize_kernels()` | Loads code onto DSP | [src/runtime/hexagon_host.cpp:261-350]() |
| `halide_hexagon_run()` | Executes pipeline | [src/runtime/hexagon_host.cpp:401-521]() |
| `halide_hexagon_device_release()` | Unloads modules | [src/runtime/hexagon_host.cpp:523-554]() |

Sources: [src/runtime/HalideRuntimeHexagonHost.h:1-90](), [src/runtime/runtime_api.cpp:102-117]()

---

## Device Interface Implementation

The Hexagon runtime implements the standard `halide_device_interface_t`:

```mermaid
graph TB
    INTF["hexagon_device_interface"]
    IMPL["hexagon_device_interface_impl"]
    
    MALLOC["device_malloc<br/>→ halide_hexagon_device_malloc"]
    FREE["device_free<br/>→ halide_hexagon_device_free"]
    SYNC["device_sync<br/>→ halide_hexagon_device_sync"]
    COPYTODEV["copy_to_device<br/>→ halide_hexagon_copy_to_device"]
    COPYTOHOST["copy_to_host<br/>→ halide_hexagon_copy_to_host"]
    
    INTF --> IMPL
    IMPL --> MALLOC
    IMPL --> FREE
    IMPL --> SYNC
    IMPL --> COPYTODEV
    IMPL --> COPYTOHOST
    
    style IMPL fill:#f9f9f9
```

**Device handle structure**:
- The `halide_buffer_t.device` field points to an `ion_device_handle` ([src/runtime/hexagon_host.cpp:13-16]())
- Contains buffer pointer and size
- Created by `halide_hexagon_wrap_device_handle()` ([src/runtime/hexagon_host.cpp:739-756]())

**Memory allocation threshold**:
- Buffers ≥ 4096 bytes: ION allocation (zero-copy capable)
- Buffers < 4096 bytes: Heap allocation (requires explicit copy)
- The threshold is defined as `min_ion_allocation_size` ([src/runtime/hexagon_host.cpp:563]())

**Buffer padding**:
- All allocations add 128 bytes ([src/runtime/hexagon_host.cpp:586]())
- Required for clamped ramp loads in HVX code
- Ensures safe access beyond buffer boundaries

Sources: [src/runtime/hexagon_host.cpp:565-756]()

---

# Page: Hexagon Offload Compilation

# Hexagon Offload Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexagonOffload.cpp](src/HexagonOffload.cpp)
- [src/runtime/HalideRuntimeHexagonHost.h](src/runtime/HalideRuntimeHexagonHost.h)
- [src/runtime/errors.cpp](src/runtime/errors.cpp)
- [src/runtime/hexagon_host.cpp](src/runtime/hexagon_host.cpp)
- [src/runtime/hexagon_remote/Makefile](src/runtime/hexagon_remote/Makefile)
- [src/runtime/hexagon_remote/bin/arm-32-android/libhalide_hexagon_host.so](src/runtime/hexagon_remote/bin/arm-32-android/libhalide_hexagon_host.so)
- [src/runtime/hexagon_remote/bin/arm-64-android/libhalide_hexagon_host.so](src/runtime/hexagon_remote/bin/arm-64-android/libhalide_hexagon_host.so)
- [src/runtime/hexagon_remote/bin/host/libhalide_hexagon_host.so](src/runtime/hexagon_remote/bin/host/libhalide_hexagon_host.so)
- [src/runtime/hexagon_remote/bin/src/halide_hexagon_remote.h](src/runtime/hexagon_remote/bin/src/halide_hexagon_remote.h)
- [src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_skel.c](src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_skel.c)
- [src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_stub.c](src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_stub.c)
- [src/runtime/hexagon_remote/halide_hexagon_remote.idl](src/runtime/hexagon_remote/halide_hexagon_remote.idl)
- [src/runtime/hexagon_remote/sim_host.cpp](src/runtime/hexagon_remote/sim_host.cpp)
- [src/runtime/runtime_api.cpp](src/runtime/runtime_api.cpp)

</details>



## Purpose and Scope

This page describes the Halide compilation infrastructure for offloading computation to Qualcomm Hexagon DSPs. It covers the `inject_hexagon_rpc` pass that transforms loops marked for Hexagon execution into RPC calls, the generation of device-side modules containing HVX-optimized code, the `HexagonLinker` used to create ELF shared objects for the DSP, and the RPC stub generation mechanism.

For information about the Hexagon runtime system, FastRPC communication protocol, and ION buffer management, see [Hexagon Runtime and FastRPC](#9.2). For details about Hexagon-specific code generation and HVX intrinsic matching, see [CPU Architecture Backends](#6.2).

## Offload Architecture Overview

The Hexagon offload system separates host-side code (running on ARM CPU) from device-side code (running on Hexagon DSP). The compilation process generates two distinct modules: a host module containing RPC invocation logic, and a device module containing the actual computation kernels optimized for Hexagon HVX vector extensions.

```mermaid
graph TD
    Pipeline["Pipeline IR"] --> Lower["Lowering Pipeline"]
    Lower --> HexOffload["inject_hexagon_rpc Pass"]
    
    HexOffload --> HostIR["Host IR<br/>RPC Invocations"]
    HexOffload --> DeviceIR["Device IR<br/>Hexagon Kernels"]
    
    HostIR --> HostCodeGen["Host CodeGen<br/>(ARM/x86)"]
    DeviceIR --> HexCodeGen["CodeGen_Hexagon<br/>HVX Optimization"]
    
    HostCodeGen --> HostModule["Host Module<br/>.o/.a"]
    HexCodeGen --> DeviceLLVM["Device LLVM IR"]
    
    DeviceLLVM --> HexLinker["HexagonLinker"]
    HexLinker --> DeviceELF["Device Shared Object<br/>.so ELF"]
    
    HostModule --> Link["Final Executable"]
    DeviceELF --> Embed["Embedded in Host"]
    Embed --> Link
    
    Link --> Runtime["Halide Runtime<br/>halide_hexagon_host"]
    Runtime --> FastRPC["FastRPC"]
    FastRPC --> DSP["Hexagon DSP"]
```

**Diagram: Hexagon Offload Compilation Flow**

The host module contains:
- `halide_hexagon_initialize_kernels` calls that load device code
- `halide_hexagon_run` calls that invoke remote functions
- Buffer management and synchronization logic

The device module contains:
- Kernel functions with HVX-optimized implementations
- Device-side helper functions
- Hexagon-specific runtime stubs

**Sources:** [src/HexagonOffload.cpp:1-1800]()

## The InjectHexagonRpc Pass

### Pass Entry Point

The `inject_hexagon_rpc` pass is invoked during the lowering pipeline. It identifies `For` loops marked with `DeviceAPI::Hexagon` and transforms them into RPC calls to device-side kernels.

```mermaid
graph TD
    LowerPipeline["lower_impl"] --> CheckHexagon{"Has DeviceAPI::Hexagon?"}
    CheckHexagon -->|No| Continue["Continue Pipeline"]
    CheckHexagon -->|Yes| CreateModule["Create device_code Module"]
    
    CreateModule --> InjectRPC["InjectHexagonRpc Mutator"]
    
    InjectRPC --> VisitFor["visit(For* loop)"]
    VisitFor --> CheckDevice{"loop->device_api == Hexagon?"}
    
    CheckDevice -->|No| RecurseFor["Recurse Normally"]
    CheckDevice -->|Yes| BuildClosure["Build Closure"]
    
    BuildClosure --> PackScalars["Pack Scalar Arguments"]
    PackScalars --> GenDeviceFunc["Generate Device Function"]
    GenDeviceFunc --> GenRPCCall["Generate RPC Call"]
    
    GenDeviceFunc --> AddToModule["Add to device_code Module"]
    GenRPCCall --> ReplaceLoop["Replace Loop with RPC"]
```

**Diagram: InjectHexagonRpc Pass Execution Flow**

The main transformation happens in `InjectHexagonRpc::visit(const For *loop)`:

| Step | Action | Location |
|------|--------|----------|
| 1. Identify Hexagon loop | Check `loop->device_api == DeviceAPI::Hexagon` | [src/HexagonOffload.cpp:733-736]() |
| 2. Generate unique name | Create `offload_rpc.*` prefixed name | [src/HexagonOffload.cpp:744]() |
| 3. Build closure | Capture all referenced buffers and scalars | [src/HexagonOffload.cpp:762-763]() |
| 4. Lower parallel tasks | Extract nested parallel constructs | [src/HexagonOffload.cpp:766-769]() |
| 5. Pack scalars | Consolidate scalar parameters into buffer | [src/HexagonOffload.cpp:777-803]() |
| 6. Replace parameters | Update buffer parameters with alignment constraints | [src/HexagonOffload.cpp:812-851]() |
| 7. Generate device function | Create `LoweredFunc` with `LinkageType::ExternalPlusArgv` | [src/HexagonOffload.cpp:861]() |
| 8. Generate RPC call | Create `halide_hexagon_run` invocation | [src/HexagonOffload.cpp:927]() |

**Sources:** [src/HexagonOffload.cpp:699-934]()

### Closure Construction

The closure mechanism captures all variables and buffers referenced by device code. This determines what data must be transferred between host and device.

```mermaid
graph LR
    subgraph "Device Loop Body"
        LoopIR["For i in [0, N)<br/>DeviceAPI::Hexagon"]
        Load["Load(input, i)"]
        Compute["compute(...)"]
        Store["Store(output, i, ...)"]
    end
    
    subgraph "Closure Analysis"
        ClosureVars["c.vars<br/>{N, factor, ...}"]
        ClosureBufs["c.buffers<br/>{input: read,<br/>output: write}"]
    end
    
    subgraph "Argument Packing"
        InputBufs["input_buffers:<br/>Buffer references"]
        OutputBufs["output_buffers:<br/>Buffer references"]
        Scalars["input_scalars:<br/>Packed in buffer"]
    end
    
    Load --> ClosureBufs
    Store --> ClosureBufs
    Compute --> ClosureVars
    
    ClosureBufs --> InputBufs
    ClosureBufs --> OutputBufs
    ClosureVars --> Scalars
    
    InputBufs --> RPCArgs["RPC Arguments"]
    OutputBufs --> RPCArgs
    Scalars --> RPCArgs
```

**Diagram: Closure Construction and Argument Packing**

The closure builder identifies:
- **Read buffers**: Added to `input_buffers` argument list
- **Write buffers**: Added to `output_buffers` argument list  
- **Scalar variables**: Packed into `scalar_indices` buffer to reduce parameter count

Scalar packing is critical because Hexagon pipelines can have many buffer parameters (min, extent, stride per dimension), which would exceed LLVM parameter limits. All `Int(32)` scalars are consolidated into a single buffer:

**Sources:** [src/HexagonOffload.cpp:762-803]()

### Device Function Generation

Device functions are generated with special linkage and calling conventions:

```mermaid
graph TD
    DeviceFunc["Device Function<br/>offload_rpc.kernel_name_argv"]
    
    DeviceFunc --> Linkage["LinkageType::ExternalPlusArgv<br/>Generates _argv variant"]
    
    DeviceFunc --> Args["Argument Structure"]
    Args --> InputArgs["Input Buffers<br/>Argument::InputBuffer"]
    Args --> OutputArgs["Output Buffers<br/>Argument::OutputBuffer"]
    Args --> ScalarArgs["Input Scalars<br/>Argument::InputScalar"]
    
    DeviceFunc --> Alignment["Buffer Alignment"]
    Alignment --> Assert["128-byte alignment assertion"]
    Alignment --> ParamAlign["Parameter::set_host_alignment(128)"]
    
    DeviceFunc --> Unpack["Buffer Unpacking"]
    Unpack --> HostPtr["buf.host = buffer_get_host(buf.buffer)"]
    Unpack --> DevicePtr["buf.device = buffer_get_device(buf.buffer)"]
```

**Diagram: Device Function Structure**

The `offload_rpc.` prefix is significant - it signals to `CodeGen_Hexagon` that arguments should be unpacked from the RPC call structure. The function is generated with:

1. **Linkage**: `LinkageType::ExternalPlusArgv` generates both standard and `_argv` variants
2. **Argument order**: Input buffers, output buffers, then scalars (required by Hexagon runtime)
3. **Alignment**: 128-byte alignment constraints for HVX vector operations
4. **Unpacking code**: Extracts host/device pointers from buffer structures

**Sources:** [src/HexagonOffload.cpp:811-861]()

## RPC Call Generation

### Host-Side RPC Invocation

The transformed host code invokes device kernels through `halide_hexagon_run`:

```mermaid
graph TD
    HostCode["Host Code"] --> PrepareArgs["Prepare Arguments"]
    
    PrepareArgs --> ArgSizes["arg_sizes: uint64_t[]<br/>Size of each argument"]
    PrepareArgs --> ArgPtrs["arg_ptrs: void*[]<br/>Pointer to each argument"]
    PrepareArgs --> ArgFlags["arg_flags: int[]<br/>Direction flags"]
    
    subgraph "Argument Structure"
        BufferArgs["For each buffer:<br/>make_struct(device, host)"]
        ScalarPack["Scalars in scalar_indices buffer"]
    end
    
    BufferArgs --> ArgPtrs
    ScalarPack --> ArgPtrs
    
    ArgSizes --> RPCCall["halide_hexagon_run(module_state,<br/>pipeline_name,<br/>state_var,<br/>arg_sizes, arg_ptrs, arg_flags)"]
    ArgPtrs --> RPCCall
    ArgFlags --> RPCCall
    
    RPCCall --> ModuleState["module_state:<br/>Persistent module handle"]
    RPCCall --> PipelineName["pipeline_name:<br/>offload_rpc.kernel_name_argv"]
    RPCCall --> StateVar["state_var:<br/>Per-function handle storage"]
```

**Diagram: Host-Side RPC Call Structure**

The argument flags encode buffer direction:
- `0x1`: Read flag (input buffer)
- `0x2`: Write flag (output buffer)
- `0x0`: Neither flag (scalar argument)

The argument array is terminated with a size of 0.

**Sources:** [src/HexagonOffload.cpp:864-927]()

### Runtime RPC Protocol

The runtime implements the actual RPC communication:

```mermaid
graph TD
    RPCCall["halide_hexagon_run"] --> GetSymbol["Get symbol handle<br/>(cached in function pointer)"]
    
    GetSymbol --> MapArgs["map_arguments:<br/>Prepare remote_buffer structs"]
    
    MapArgs --> InputMap["Map input buffers<br/>(flag & 0x3) == 0x1"]
    MapArgs --> OutputMap["Map output buffers<br/>(flag & 0x2) == 0x2"]
    MapArgs --> ScalarMap["Map scalar arguments<br/>(flag & 0x3) == 0x0"]
    
    InputMap --> CheckDevice{"Has device handle?"}
    CheckDevice -->|Yes| UseION["Use ION buffer pointer<br/>Zero-copy"]
    CheckDevice -->|No| UseHost["Use host pointer<br/>FastRPC copies"]
    
    UseION --> RemoteRun["remote_run(module, function,<br/>input_buffers, input_count,<br/>output_buffers, output_count,<br/>input_scalars, scalar_count)"]
    UseHost --> RemoteRun
    OutputMap --> RemoteRun
    ScalarMap --> RemoteRun
    
    RemoteRun --> FastRPC["FastRPC IPC"]
    FastRPC --> DSPExec["DSP Execution"]
```

**Diagram: Runtime RPC Protocol Flow**

The `hexagon_device_pointer` structure passed from the compiler contains:
- `dev`: Device handle (uint64) for ION-allocated buffers
- `host`: Host pointer (uint8*) for standard allocations

For buffers with device handles (allocated via `halide_hexagon_device_malloc`), the runtime uses the ION buffer pointer directly, enabling zero-copy data sharing with the DSP.

**Sources:** [src/runtime/hexagon_host.cpp:401-521]()

## HexagonLinker and ELF Generation

### Linker Architecture

The `HexagonLinker` class creates position-independent ELF shared objects for Hexagon from LLVM-generated object files:

```mermaid
graph TD
    LLVMObj["LLVM Object File<br/>Hexagon ELF Relocatable"] --> Parse["ELF Parser<br/>Elf::Object"]
    
    Parse --> Sections["Extract Sections<br/>.text, .rodata, .data, etc."]
    Parse --> Symbols["Extract Symbols<br/>Functions, globals"]
    Parse --> Relocs["Extract Relocations<br/>Branch, GOT, PLT"]
    
    subgraph "HexagonLinker Processing"
        LinkSections["link_sections:<br/>Combine from multiple objects"]
        ResolveSyms["Resolve symbols:<br/>Local, global, undefined"]
        BuildGOT["Build GOT<br/>(Global Offset Table)"]
        BuildPLT["Build PLT<br/>(Procedure Linkage Table)"]
        ApplyRelocs["Apply relocations"]
    end
    
    Sections --> LinkSections
    Symbols --> ResolveSyms
    
    ResolveSyms --> BuildGOT
    Relocs --> BuildGOT
    ResolveSyms --> BuildPLT
    Relocs --> BuildPLT
    
    BuildGOT --> ApplyRelocs
    BuildPLT --> ApplyRelocs
    Relocs --> ApplyRelocs
    
    ApplyRelocs --> WriteDynamic["Write .dynamic section"]
    WriteDynamic --> WriteELF["Write ELF shared object"]
    
    WriteELF --> SharedLib["libhalide_kernels.so<br/>Hexagon DSP executable"]
```

**Diagram: HexagonLinker ELF Generation Process**

**Sources:** [src/HexagonOffload.cpp:551-653]()

### Relocation Processing

The linker handles Hexagon-specific relocations to ensure position-independent code:

| Relocation Type | Purpose | Implementation |
|----------------|---------|---------------|
| `R_HEX_B22_PCREL` | 22-bit PC-relative branch | [src/HexagonOffload.cpp:425-427]() |
| `R_HEX_B15_PCREL` | 15-bit PC-relative branch | [src/HexagonOffload.cpp:428-430]() |
| `R_HEX_B7_PCREL` | 7-bit PC-relative branch | [src/HexagonOffload.cpp:432-434]() |
| `R_HEX_GOT_32_6_X` | GOT access (32-bit, shifted) | [src/HexagonOffload.cpp:527-530]() |
| `R_HEX_GOT_16_X` | GOT access (16-bit) | [src/HexagonOffload.cpp:531-534]() |
| `R_HEX_32_PCREL` | 32-bit PC-relative | [src/HexagonOffload.cpp:521-522]() |

The `do_reloc` function applies relocations by patching instruction bits according to Hexagon's instruction encoding:

```mermaid
graph TD
    Reloc["Relocation Entry"] --> CalcValue["Calculate relocation value<br/>S (symbol) + A (addend) - P (location)"]
    
    CalcValue --> GetInst["Read instruction word<br/>uint32_t inst"]
    
    GetInst --> DetectFormat{"Instruction Format"}
    
    DetectFormat -->|Standard| StandardMask["Use predefined mask"]
    DetectFormat -->|Duplex| DuplexMask["Handle subinstructions"]
    DetectFormat -->|Unknown| InferMask["Infer mask from encoding"]
    
    StandardMask --> ApplyBits["Apply value bits to mask"]
    DuplexMask --> ApplyBits
    InferMask --> ApplyBits
    
    ApplyBits --> Verify{"Verify all bits consumed?"}
    Verify -->|No| Error["Relocation overflow error"]
    Verify -->|Yes| WriteInst["Write patched instruction"]
```

**Diagram: Hexagon Relocation Processing**

The relocation logic must handle Hexagon's unique instruction encodings, including duplex instructions (pairs of 16-bit subinstructions) and various immediate field formats.

**Sources:** [src/HexagonOffload.cpp:245-382](), [src/HexagonOffload.cpp:384-549]()

### PLT and GOT Generation

For position-independent code, the linker generates PLT (Procedure Linkage Table) and GOT (Global Offset Table) entries:

```mermaid
graph TD
    ExtSymbol["External Symbol Reference"] --> NeedsPLT{"needs_plt_entry?"}
    
    NeedsPLT -->|Yes| CreateGOT["Create GOT entry<br/>R_HEX_JMP_SLOT relocation"]
    NeedsPLT -->|No| DirectRef["Direct reference"]
    
    CreateGOT --> CreatePLT["Create PLT stub code"]
    
    CreatePLT --> PLTCode["PLT instruction sequence:<br/>immext #0<br/>r14 = add(pc, ##GOTn@PCREL)<br/>r28 = memw(r14)<br/>jumpr r28"]
    
    PLTCode --> PatchPLT["Patch PLT with relocations:<br/>R_HEX_B32_PCREL_X<br/>R_HEX_6_PCREL_X"]
    
    PatchPLT --> PLTSymbol["Generate PLT symbol:<br/>plt_symbol_name"]
    
    PLTSymbol --> RedirectCalls["Redirect calls to PLT stub"]
```

**Diagram: PLT Entry Generation**

The PLT stub loads the actual function address from the GOT and jumps to it. This indirection allows the dynamic linker to resolve external symbols at load time.

**Sources:** [src/HexagonOffload.cpp:600-641]()

## Module Integration

### Shared Runtime and Device Module

The offload system generates two embedded modules:

```mermaid
graph TD
    Compile["Compilation"] --> GenSharedRuntime["Generate shared runtime<br/>runtime_module_name"]
    Compile --> GenDeviceCode["Generate device code<br/>pipeline_module_name"]
    
    subgraph "Shared Runtime Module"
        SharedRuntimeELF["libhalide_shared_runtime.so"]
        RuntimeFuncs["Runtime functions:<br/>malloc, free, trace, etc."]
    end
    
    subgraph "Device Code Module"
        DeviceCodeELF["libhalide_hexagon_code.so"]
        KernelFuncs["Kernel functions:<br/>offload_rpc.*_argv"]
        ParallelTasks["Parallel task closures"]
    end
    
    GenSharedRuntime --> SharedRuntimeELF
    SharedRuntimeELF --> RuntimeFuncs
    
    GenDeviceCode --> DeviceCodeELF
    DeviceCodeELF --> KernelFuncs
    DeviceCodeELF --> ParallelTasks
    
    subgraph "Host Module"
        InitCall["halide_hexagon_initialize_kernels"]
        RunCall["halide_hexagon_run"]
    end
    
    SharedRuntimeELF --> InitCall
    DeviceCodeELF --> InitCall
    
    InitCall --> LoadLibrary["remote_load_library:<br/>Load both SOs on DSP"]
    
    RunCall --> GetSymbol["remote_get_symbol:<br/>Find kernel function"]
    GetSymbol --> Execute["remote_run:<br/>Execute kernel"]
```

**Diagram: Shared Runtime and Device Module Integration**

The initialization sequence:
1. Host calls `halide_hexagon_initialize_kernels` with both runtime and device code
2. Runtime calls `remote_load_library` twice (shared runtime, then device code)
3. Device code links against shared runtime
4. `halide_hexagon_run` looks up symbols in device code module

**Sources:** [src/HexagonOffload.cpp:659-660](), [src/HexagonOffload.cpp:941-956]()

### Buffer Embedding

Both modules are embedded as `Buffer<uint8_t>` constants in the host code:

```mermaid
graph LR
    SharedRuntimeBuf["Buffer: halide_shared_runtime.buffer"] 
    DeviceCodeBuf["Buffer: halide_hexagon_code.buffer"]
    
    SharedRuntimeBuf --> ExtractPtr["buffer_get_host:<br/>Get pointer"]
    DeviceCodeBuf --> ExtractPtr
    
    SharedRuntimeBuf --> ExtractSize["buffer_get_extent(0):<br/>Get size"]
    DeviceCodeBuf --> ExtractSize
    
    ExtractPtr --> InitKernels["halide_hexagon_initialize_kernels"]
    ExtractSize --> InitKernels
```

**Diagram: Embedded Module Access**

The runtime extracts the embedded binary data and passes it to the Hexagon loader via FastRPC.

**Sources:** [src/HexagonOffload.cpp:946-955]()

## Remote Execution Environment

### Simulator vs Hardware

The offload system supports two execution modes:

| Mode | Implementation | Connection |
|------|---------------|------------|
| **Hardware** | FastRPC | `/dev/adsprpc-smd` device file |
| **Simulator** | HexagonWrapper | Direct simulator API calls |

For simulator execution, the host-side runtime links with `libwrapper.so` (Hexagon ISS wrapper):

**Sources:** [src/runtime/hexagon_remote/sim_host.cpp:1-600]()

### RPC Stub Generation

The RPC interface is defined in IDL and compiled to stub/skel code:

```mermaid
graph LR
    IDL["halide_hexagon_remote.idl"] --> QAIC["qaic compiler"]
    
    QAIC --> Stub["halide_hexagon_remote_stub.c<br/>Host-side marshaling"]
    QAIC --> Skel["halide_hexagon_remote_skel.c<br/>Device-side unmarshaling"]
    QAIC --> Header["halide_hexagon_remote.h<br/>Interface definitions"]
    
    Stub --> HostLib["libhalide_hexagon_host.so"]
    Skel --> DeviceLib["libhalide_hexagon_remote_skel.so"]
    
    HostLib --> Marshaling["Serialize arguments:<br/>buffers, scalars, handles"]
    DeviceLib --> Unmarshaling["Deserialize arguments:<br/>Reconstruct remote_buffer"]
    
    Marshaling --> FastRPC["FastRPC IPC"]
    FastRPC --> Unmarshaling
    
    Unmarshaling --> Dispatch["Dispatch to implementation:<br/>halide_hexagon_remote_run_v2"]
```

**Diagram: RPC Stub/Skel Code Generation**

The IDL defines the RPC interface with operations like:
- `load_library`: Load shared object on DSP
- `get_symbol_v4`: Resolve symbol in loaded module
- `run_v2`: Execute kernel with buffer and scalar arguments
- `release_library`: Unload module

**Sources:** [src/runtime/hexagon_remote/halide_hexagon_remote.idl:1-55](), [src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_stub.c:1-1000](), [src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_skel.c:1-1000]()

## Error Handling and Debugging

### Remote Logging

Device-side code can emit log messages via `remote_poll_log`:

```mermaid
graph TD
    DeviceLog["Device: printf/log_printf"] --> LogBuffer["Remote log buffer"]
    
    HostPoll["Host: poll_log(user_context)"] --> RemoteCall["remote_poll_log"]
    
    RemoteCall --> ReadBuffer["Read log buffer"]
    ReadBuffer --> ReturnMsg["Return message string"]
    
    ReturnMsg --> HostPrint["halide_print(user_context, message)"]
```

**Diagram: Remote Logging Flow**

The host runtime calls `poll_log` after every RPC operation to retrieve and print device-side log messages.

**Sources:** [src/runtime/hexagon_host.cpp:68-90]()

### Alignment Assertions

Device code includes runtime assertions for buffer alignment:

```mermaid
graph TD
    BufferArg["Buffer Argument"] --> CheckAlign["Check alignment:<br/>host_ptr % 128 == 0"]
    
    CheckAlign -->|Fail| Error["halide_error_unaligned_host_ptr"]
    CheckAlign -->|Pass| Continue["Continue execution"]
    
    Error --> Abort["Abort kernel execution"]
```

**Diagram: Buffer Alignment Validation**

These assertions catch common issues where host-allocated buffers don't meet Hexagon's 128-byte alignment requirement for HVX operations.

**Sources:** [src/HexagonOffload.cpp:837-842]()

---

# Page: Hexagon Runtime and FastRPC

# Hexagon Runtime and FastRPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexagonOffload.cpp](src/HexagonOffload.cpp)
- [src/runtime/HalideRuntimeHexagonHost.h](src/runtime/HalideRuntimeHexagonHost.h)
- [src/runtime/errors.cpp](src/runtime/errors.cpp)
- [src/runtime/hexagon_host.cpp](src/runtime/hexagon_host.cpp)
- [src/runtime/hexagon_remote/Makefile](src/runtime/hexagon_remote/Makefile)
- [src/runtime/hexagon_remote/bin/arm-32-android/libhalide_hexagon_host.so](src/runtime/hexagon_remote/bin/arm-32-android/libhalide_hexagon_host.so)
- [src/runtime/hexagon_remote/bin/arm-64-android/libhalide_hexagon_host.so](src/runtime/hexagon_remote/bin/arm-64-android/libhalide_hexagon_host.so)
- [src/runtime/hexagon_remote/bin/host/libhalide_hexagon_host.so](src/runtime/hexagon_remote/bin/host/libhalide_hexagon_host.so)
- [src/runtime/hexagon_remote/bin/src/halide_hexagon_remote.h](src/runtime/hexagon_remote/bin/src/halide_hexagon_remote.h)
- [src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_skel.c](src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_skel.c)
- [src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_stub.c](src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_stub.c)
- [src/runtime/hexagon_remote/halide_hexagon_remote.idl](src/runtime/hexagon_remote/halide_hexagon_remote.idl)
- [src/runtime/hexagon_remote/sim_host.cpp](src/runtime/hexagon_remote/sim_host.cpp)
- [src/runtime/runtime_api.cpp](src/runtime/runtime_api.cpp)

</details>



## Purpose and Scope

This document describes the Halide runtime system for Qualcomm Hexagon DSPs, focusing on the host-side runtime infrastructure and the FastRPC communication mechanism. It covers how Halide pipelines offload computation to Hexagon hardware or simulators, including memory management with ION buffers, remote procedure call mechanics, and device interface implementation.

For information about the compilation and code generation aspects of Hexagon offload, see [Hexagon Offload Compilation](#9.1). For general runtime concepts and device interface abstractions, see [Device Interface Abstraction](#7.2).

---

## Architecture Overview

The Hexagon runtime uses a split architecture where the host CPU communicates with the Hexagon DSP (or simulator) via FastRPC. The system consists of three main components:

```mermaid
graph TB
    subgraph "Host Process ARM/x86"
        UserCode["User Application"]
        HostRT["libhalide_hexagon_host.so<br/>Host Runtime"]
        FastRPC["FastRPC Client<br/>/dev/adsprpc-smd"]
    end
    
    subgraph "Hexagon DSP or Simulator"
        RemoteSkel["libhalide_hexagon_remote_skel.so<br/>RPC Skeleton"]
        Pipeline["Halide Pipeline Code<br/>HVX Kernels"]
        QuRT["QuRT OS"]
    end
    
    UserCode --> |"halide_hexagon_run"| HostRT
    HostRT --> |"RPC Messages"| FastRPC
    FastRPC -.->|"IPC/Shared Memory"| RemoteSkel
    RemoteSkel --> |"Execute"| Pipeline
    Pipeline --> QuRT
    
    HostRT --> ION["ION Buffers<br/>Zero-Copy Memory"]
    ION -.-> |"Mapped to DSP"| RemoteSkel
```

**Host-side Components:**
- `libhalide_hexagon_host.so` - Main runtime library providing device interface implementation
- FastRPC client - Kernel driver interface for communication with DSP

**DSP-side Components:**
- `libhalide_hexagon_remote_skel.so` - RPC skeleton handling incoming calls
- Pipeline shared objects - Compiled Halide kernels with HVX code
- QuRT - Qualcomm Real-Time OS running on the DSP

**Sources:** [src/runtime/hexagon_host.cpp:1-250](), [src/runtime/HalideRuntimeHexagonHost.h:1-70]()

---

## FastRPC Protocol

FastRPC is Qualcomm's remote procedure call mechanism for communicating between the application processor and the DSP. The protocol is defined using an IDL (Interface Definition Language) file that generates stub/skeleton code.

### IDL Interface Definition

```mermaid
graph LR
    IDL["halide_hexagon_remote.idl"]
    IDL --> QAIC["qaic Compiler"]
    QAIC --> Stub["halide_hexagon_remote_stub.c<br/>Host Stubs"]
    QAIC --> Skel["halide_hexagon_remote_skel.c<br/>DSP Skeleton"]
    
    Stub --> HostLib["libhalide_hexagon_host.so"]
    Skel --> RemoteLib["libhalide_hexagon_remote_skel.so"]
```

### Core RPC Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `load_library` | Load pipeline shared object on DSP | soname, code buffer → module handle |
| `get_symbol_v4` | Resolve function symbol in module | module handle, name → symbol handle |
| `run_v2` | Execute pipeline with buffers | module, symbol, input/output buffers, scalars |
| `release_library` | Unload module from DSP | module handle |
| `poll_log` | Retrieve debug messages from DSP | → log string, bytes read |
| `power_hvx_on/off` | Control HVX power state | none |
| `set_performance` | Configure DSP performance | MIPS, bandwidth, latency settings |

The IDL defines a buffer type as a sequence of octets with data pointer and length:

```c
typedef struct _halide_hexagon_remote_buffer__seq_octet {
    unsigned char* data;
    int dataLen;
} halide_hexagon_remote_buffer;
```

**Sources:** [src/runtime/hexagon_remote/halide_hexagon_remote.idl:1-52](), [src/runtime/hexagon_remote/bin/src/halide_hexagon_remote.h:32-48]()

---

## Host Runtime Implementation

### Initialization Sequence

```mermaid
sequenceDiagram
    participant User
    participant Runtime as "hexagon_host.cpp"
    participant Loader as "Dynamic Loader"
    participant FastRPC as "FastRPC Driver"
    
    User->>Runtime: halide_hexagon_initialize_kernels
    Runtime->>Runtime: init_hexagon_runtime()
    Runtime->>Loader: Load libhalide_hexagon_host.so
    Runtime->>Runtime: Resolve RPC function pointers
    Note over Runtime: remote_load_library<br/>remote_get_symbol<br/>remote_run, etc.
    Runtime->>Runtime: host_malloc_init()
    Runtime->>FastRPC: remote_load_library(runtime_so)
    FastRPC-->>Runtime: shared_runtime handle
    Runtime->>FastRPC: remote_load_library(pipeline_so)
    FastRPC-->>Runtime: module handle
    Runtime-->>User: Success
```

The initialization process dynamically loads the FastRPC symbols to avoid hard dependencies:

```mermaid
graph TD
    Init["init_hexagon_runtime()"] --> LoadLib["halide_load_library<br/>libhalide_hexagon_host.so"]
    LoadLib --> GetSyms["Get Required Symbols"]
    GetSyms --> RLL["remote_load_library"]
    GetSyms --> RGS["remote_get_symbol"]
    GetSyms --> RRun["remote_run"]
    GetSyms --> RRL["remote_release_library"]
    GetSyms --> HostMalloc["host_malloc_init/deinit<br/>host_malloc/free"]
    GetSyms --> Optional["Optional Symbols"]
    Optional --> PollLog["remote_poll_log"]
    Optional --> Profiler["remote_poll_profiler_state"]
    Optional --> Power["remote_power_hvx_on/off"]
    Optional --> Perf["remote_set_performance*"]
```

**Sources:** [src/runtime/hexagon_host.cpp:134-213](), [src/runtime/hexagon_host.cpp:48-64]()

### Module State Management

The runtime maintains a linked list of loaded modules to track all DSP-side resources:

```mermaid
graph LR
    StateList["state_list<br/>(global)"] --> MS1["module_state"]
    MS1 --> |"next"| MS2["module_state"]
    MS2 --> |"next"| MS3["module_state"]
    MS3 --> |"next"| NULL
    
    MS1 --> Module1["DSP Module Handle"]
    MS2 --> Module2["DSP Module Handle"]
    MS3 --> Module3["DSP Module Handle"]
    
    SharedRT["shared_runtime<br/>(global)"] --> RuntimeMod["Shared Runtime Module"]
```

Each `module_state` structure contains:
- `halide_hexagon_handle_t module` - DSP-side module handle
- `module_state *next` - Linked list pointer

The global `shared_runtime` handle points to the common runtime library loaded once and shared across all pipelines.

**Sources:** [src/runtime/hexagon_host.cpp:219-224](), [src/runtime/hexagon_host.cpp:261-350]()

---

## Memory Management and ION Buffers

### Device Handle Structure

The Hexagon runtime uses a custom device handle type to store buffer information:

```mermaid
graph TB
    HalideBuf["halide_buffer_t"] --> DeviceField["device: uint64_t"]
    DeviceField --> Handle["ion_device_handle*"]
    
    Handle --> Buffer["buffer: void*<br/>ION or malloc ptr"]
    Handle --> Size["size: size_t<br/>allocation size"]
    
    HalideBuf --> Host["host: uint8_t*<br/>Host pointer"]
    Host -.->|"Zero-copy:<br/>host == buffer"| Buffer
```

**Sources:** [src/runtime/hexagon_host.cpp:13-16](), [src/runtime/hexagon_host.cpp:739-756]()

### Allocation Strategy

The runtime uses different allocation strategies based on buffer size:

```mermaid
graph TD
    Alloc["halide_hexagon_device_malloc"] --> SizeCheck{"size >= 4096?"}
    SizeCheck -->|Yes| ION["Use ION Allocation<br/>host_malloc(size)"]
    SizeCheck -->|No| Regular["Use Regular malloc<br/>halide_malloc(size)"]
    
    ION --> ZeroCopy["Set buf->host = ion_ptr<br/>Zero-copy enabled"]
    Regular --> Copy["buf->host separate<br/>Requires copy"]
    
    ZeroCopy --> Wrap["halide_hexagon_wrap_device_handle"]
    Copy --> Wrap
    
    Wrap --> SetDevice["buf->device = handle<br/>buf->device_interface = hexagon"]
```

The threshold `min_ion_allocation_size = 4096` bytes determines when to use ION buffers for zero-copy access versus regular heap allocations that require explicit copying.

**Sources:** [src/runtime/hexagon_host.cpp:556-641](), [src/runtime/hexagon_host.cpp:565-626]()

### Copy Operations

```mermaid
sequenceDiagram
    participant User
    participant Runtime as "hexagon_host.cpp"
    participant ION as "ION Buffer"
    participant DSP as "Hexagon DSP"
    
    alt Zero-Copy Path (ION buffer)
        User->>Runtime: halide_hexagon_copy_to_device
        Runtime->>ION: Already mapped
        Note over Runtime,DSP: No actual copy needed<br/>DSP accesses same memory
        Runtime-->>User: Success
    else Copy Path (malloc buffer)
        User->>Runtime: halide_hexagon_copy_to_device
        Runtime->>Runtime: make_host_to_device_copy()
        Runtime->>ION: memcpy(device_ptr, host_ptr)
        Runtime-->>User: Success
    end
```

**Sources:** [src/runtime/hexagon_host.cpp:679-730]()

---

## Pipeline Execution Flow

### RPC Call Construction

When executing a Hexagon pipeline, the runtime constructs an RPC call with buffer and scalar arguments:

```mermaid
graph TD
    Run["halide_hexagon_run"] --> GetSym{"Function<br/>symbol cached?"}
    GetSym -->|No| GetSymbol["remote_get_symbol<br/>Resolve function"]
    GetSym -->|Yes| MapArgs["map_arguments"]
    GetSymbol --> MapArgs
    
    MapArgs --> InputBufs["Map Input Buffers<br/>flag & 0x3 == 0x1"]
    MapArgs --> OutputBufs["Map Output Buffers<br/>flag & 0x2 == 0x2"]
    MapArgs --> Scalars["Map Input Scalars<br/>flag == 0x0"]
    
    InputBufs --> PrepareRPC["Prepare remote_buffer array"]
    OutputBufs --> PrepareRPC
    Scalars --> PrepareRPC
    
    PrepareRPC --> RPC["remote_run(module, function,<br/>inputs, outputs, scalars)"]
    
    RPC --> Profile{"Profiling<br/>enabled?"}
    Profile -->|Yes| SetupProf["Setup get_remote_profiler_state"]
    Profile -->|No| Execute["DSP Execution"]
    SetupProf --> Execute
    
    Execute --> PollLog["poll_log()<br/>Check for messages"]
    PollLog --> Return["Return result"]
```

**Sources:** [src/runtime/hexagon_host.cpp:401-521](), [src/runtime/hexagon_host.cpp:361-397]()

### Argument Mapping

The `map_arguments` function converts Halide buffer arguments into FastRPC `remote_buffer` structures:

```mermaid
graph LR
    subgraph "Host Arguments"
        Args["args[] array"] --> ArgFlags["arg_flags[]"]
        Args --> ArgSizes["arg_sizes[]"]
    end
    
    subgraph "Argument Processing"
        Process["map_arguments"] --> CheckFlag{"arg_flags[i]<br/>& flag_mask"}
        CheckFlag -->|"Matches"| CheckDevice{"Has device<br/>handle?"}
        CheckDevice -->|Yes| UseION["Use ION buffer<br/>data = ion->buffer<br/>dataLen = ion->size"]
        CheckDevice -->|No| UseHost["Use host pointer<br/>data = host<br/>dataLen = arg_sizes[i]"]
        CheckFlag -->|"No match"| Skip["Skip argument"]
    end
    
    subgraph "Remote Buffer"
        UseION --> RemBuf["remote_buffer{<br/>data, dataLen}"]
        UseHost --> RemBuf
    end
```

Argument flags encoding:
- `0x1` (bit 0) - Buffer is read (input)
- `0x2` (bit 1) - Buffer is written (output)
- `0x0` - Scalar argument (neither bit set)

**Sources:** [src/runtime/hexagon_host.cpp:361-397](), [src/runtime/hexagon_host.cpp:436-470]()

---

## Simulator Support

The Hexagon runtime provides simulator support for development and testing without hardware:

```mermaid
graph TB
    subgraph "Simulator Path"
        SimHost["sim_host.cpp"] --> HexWrap["HexagonWrapper<br/>Simulator API"]
        HexWrap --> SimRemote["hexagon_sim_remote<br/>DSP Binary"]
        
        InitSim["init_sim()"] --> Configure["Configure Simulator"]
        Configure --> ExecPath["Set executable:<br/>HL_HEXAGON_SIM_REMOTE"]
        Configure --> NullPtr["ConfigureNULLPointerBehavior"]
        Configure --> MemFill["ConfigureMemFill<br/>HL_HEXAGON_MEMFILL"]
        Configure --> Timing["ConfigureTimingMode<br/>HL_HEXAGON_TIMING"]
        Configure --> Trace["SetTracing<br/>PC/Memory traces"]
        Configure --> Debug["ConfigureRemoteDebug<br/>HL_HEXAGON_SIM_DBG_PORT"]
        Configure --> Load["LoadExecutableBinary"]
    end
    
    subgraph "Hardware Path"
        HWHost["hexagon_host.cpp"] --> FastRPCDrv["FastRPC Driver<br/>/dev/adsprpc-smd"]
        FastRPCDrv --> HexDSP["Hexagon DSP<br/>Hardware"]
    end
    
    Choice{"libhalide_hexagon_host.so"} --> SimHost
    Choice --> HWHost
```

### Simulator Memory Operations

```mermaid
sequenceDiagram
    participant Host as "sim_host.cpp"
    participant Wrapper as "HexagonWrapper"
    participant Sim as "Hexagon Simulator"
    
    Host->>Host: write_memory(dest, src, size)
    loop For each aligned chunk (8/4/2/1 bytes)
        Host->>Wrapper: WriteMemory(dest, chunk_size, data)
        Wrapper->>Sim: Write to simulated memory
    end
    
    Host->>Host: send_message(msg, args)
    Host->>Wrapper: ReadSymbolValue("rpc_call")
    Host->>Sim: Write message ID to rpc_call
    loop For each argument
        Host->>Wrapper: ReadSymbolValue("rpc_argN")
        Host->>Sim: Write argument to rpc_argN
    end
    
    loop Until message complete
        Host->>Wrapper: Step(1000 cycles)
        Sim-->>Host: Execution state
        Host->>Sim: Read rpc_call for completion
    end
    
    Host->>Sim: Read rpc_ret for result
    Sim-->>Host: Return value
```

**Sources:** [src/runtime/hexagon_remote/sim_host.cpp:1-130](), [src/runtime/hexagon_remote/sim_host.cpp:132-191](), [src/runtime/hexagon_remote/sim_host.cpp:196-285]()

---

## Device Interface Implementation

The Hexagon runtime implements the standard Halide device interface:

```mermaid
graph TB
    Interface["halide_device_interface_t<br/>hexagon_device_interface"] --> Impl["halide_device_interface_impl_t"]
    
    Impl --> Malloc["device_malloc:<br/>halide_hexagon_device_malloc"]
    Impl --> Free["device_free:<br/>halide_hexagon_device_free"]
    Impl --> CopyToHost["copy_to_host:<br/>halide_hexagon_copy_to_host"]
    Impl --> CopyToDevice["copy_to_device:<br/>halide_hexagon_copy_to_device"]
    Impl --> Sync["device_sync:<br/>halide_hexagon_device_sync"]
    Impl --> Release["device_release:<br/>halide_hexagon_device_release"]
    Impl --> Wrap["wrap_native:<br/>halide_hexagon_wrap_device_handle"]
    Impl --> Detach["detach_native:<br/>halide_hexagon_detach_device_handle"]
```

### Buffer Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Unallocated: halide_buffer_t created
    Unallocated --> DeviceAllocated: halide_hexagon_device_malloc
    Unallocated --> Wrapped: halide_hexagon_wrap_device_handle
    
    DeviceAllocated --> HostDirty: Modify on DSP
    DeviceAllocated --> DeviceDirty: Modify on host
    
    HostDirty --> Synced: halide_hexagon_copy_to_host
    DeviceDirty --> Synced: halide_hexagon_copy_to_device
    
    Synced --> DeviceAllocated: continue processing
    
    DeviceAllocated --> Released: halide_hexagon_device_free
    Wrapped --> Detached: halide_hexagon_detach_device_handle
    
    Released --> [*]
    Detached --> [*]
```

**Sources:** [src/runtime/hexagon_host.cpp:767-875]()

---

## Performance and Power Management

### HVX Power Control

The Hexagon Vector eXtensions (HVX) can be powered on/off to save energy:

```mermaid
sequenceDiagram
    participant User
    participant Host as "hexagon_host.cpp"
    participant FastRPC
    participant DSP
    
    User->>Host: halide_hexagon_power_hvx_on
    Host->>FastRPC: remote_power_hvx_on()
    FastRPC->>DSP: Power on HVX units
    DSP-->>FastRPC: Success
    FastRPC-->>Host: 0
    Host-->>User: 0
    
    Note over User,DSP: Execute multiple pipelines<br/>with HVX powered on
    
    User->>Host: halide_hexagon_power_hvx_off
    Host->>FastRPC: remote_power_hvx_off()
    FastRPC->>DSP: Power off HVX units
    DSP-->>FastRPC: Success
    FastRPC-->>Host: 0
    Host-->>User: 0
```

### Performance Configuration

The runtime can configure DSP performance parameters:

| Function | Parameters | Purpose |
|----------|-----------|---------|
| `halide_hexagon_set_performance_mode` | mode (int) | Set predefined performance mode |
| `halide_hexagon_set_performance` | set_mips, mipsPerThread, mipsTotal | Configure MIPS allocation |
| | set_bus_bw, bwMegabytesPerSec | Configure bus bandwidth |
| | busbwUsagePercentage | Set bandwidth usage percentage |
| | set_latency, latency | Configure latency target |
| `halide_hexagon_set_thread_priority` | priority (int) | Set DSP thread priority |

**Sources:** [src/runtime/HalideRuntimeHexagonHost.h:56-81](), [src/runtime/hexagon_remote/halide_hexagon_remote.idl:40-52]()

---

## Build System Integration

The Hexagon runtime components are built using a dedicated Makefile system:

```mermaid
graph TB
    subgraph "Build Inputs"
        IDL["halide_hexagon_remote.idl"]
        HostSrc["android/host_*.cpp"]
        RemoteSrc["qurt/halide_remote.cpp<br/>qurt/sim_remote.cpp"]
    end
    
    subgraph "Code Generation"
        IDL --> QAIC["qaic Compiler<br/>Hexagon SDK"]
        QAIC --> Stub["halide_hexagon_remote_stub.c"]
        QAIC --> Skel["halide_hexagon_remote_skel.c"]
    end
    
    subgraph "Host Libraries"
        Stub --> HostLib["libhalide_hexagon_host.so"]
        HostSrc --> HostLib
        HostLib --> Android64["arm-64-android"]
        HostLib --> Android32["arm-32-android"]
        HostLib --> SimHost["host (x86 simulator)"]
    end
    
    subgraph "Remote Libraries"
        Skel --> RemoteLib["libhalide_hexagon_remote_skel.so"]
        RemoteSrc --> RemoteLib
        RemoteLib --> V65["v65/libhalide_hexagon_remote_skel.so"]
        RemoteLib --> Signed["v65/signed_by_debug/"]
        RemoteSrc --> SimRemote["v65/hexagon_sim_remote"]
    end
```

Key build variables:
- `HEXAGON_SDK_ROOT` - Path to Qualcomm Hexagon SDK
- `HEXAGON_TOOLS_ROOT` - Path to Hexagon compiler toolchain
- `HEXAGON_QAIC` - Path to qaic IDL compiler
- `ANDROID_NDK_ROOT` - Path to Android NDK for host libraries

**Sources:** [src/runtime/hexagon_remote/Makefile:1-215]()