<!-- source: DeepWiki mcp.deepwiki.com · repo halide/Halide · page 1 Overview · fetched 2026-11-17 -->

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

