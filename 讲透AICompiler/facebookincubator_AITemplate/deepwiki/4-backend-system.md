<!-- source: DeepWiki mcp.deepwiki.com · repo facebookincubator/AITemplate · page 4 Backend System · fetched 2026-11-17 -->

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/env.rst](docs/source/reference/env.rst)
- [python/aitemplate/backend/builder.py](python/aitemplate/backend/builder.py)
- [python/aitemplate/backend/cuda/groupnorm/groupnorm_common.py](python/aitemplate/backend/cuda/groupnorm/groupnorm_common.py)
- [python/aitemplate/backend/cuda/groupnorm/groupnorm_kernel.cuh](python/aitemplate/backend/cuda/groupnorm/groupnorm_kernel.cuh)
- [python/aitemplate/backend/cuda/groupnorm/layer_norm.cuh](python/aitemplate/backend/cuda/groupnorm/layer_norm.cuh)
- [python/aitemplate/backend/cuda/layernorm_sigmoid_mul/layer_norm.cuh](python/aitemplate/backend/cuda/layernorm_sigmoid_mul/layer_norm.cuh)
- [python/aitemplate/backend/cuda/target_def.py](python/aitemplate/backend/cuda/target_def.py)
- [python/aitemplate/backend/cuda/tensor/concatenate_fast.cuh](python/aitemplate/backend/cuda/tensor/concatenate_fast.cuh)
- [python/aitemplate/backend/rocm/target_def.py](python/aitemplate/backend/rocm/target_def.py)
- [python/aitemplate/backend/target.py](python/aitemplate/backend/target.py)
- [python/aitemplate/utils/__init__.py](python/aitemplate/utils/__init__.py)
- [python/aitemplate/utils/debug_settings.py](python/aitemplate/utils/debug_settings.py)
- [python/aitemplate/utils/environ.py](python/aitemplate/utils/environ.py)
- [python/aitemplate/utils/import_path.py](python/aitemplate/utils/import_path.py)
- [python/aitemplate/utils/misc.py](python/aitemplate/utils/misc.py)
- [static/csrc/standalone.cpp](static/csrc/standalone.cpp)
- [static/include/cuda_device_functions.h](static/include/cuda_device_functions.h)
- [static/include/kernels/debug_string.h](static/include/kernels/debug_string.h)
- [static/include/kernels/kat_printf.h](static/include/kernels/kat_printf.h)
- [static/include/rocm_device_functions.h](static/include/rocm_device_functions.h)
- [tests/unittest/ops/test_groupnorm.py](tests/unittest/ops/test_groupnorm.py)

</details>



The Backend System in AITemplate provides hardware-specific implementations for code generation, compilation, and execution on different GPU architectures. This page details the architecture, components, and interfaces that enable AITemplate to target multiple hardware platforms efficiently.

For information about specific operations implemented in backends, see [Operations](#5).

## Architecture Overview

The Backend System abstracts hardware-specific details through a `Target` interface that defines the capabilities and compilation process for each supported hardware platform. Currently, AITemplate supports two backends:

1. **CUDA** - For NVIDIA GPUs
2. **ROCm** - For AMD GPUs 

The Backend System translates the AITemplate IR into optimized hardware-specific code, handles the compilation process, and provides runtime utilities for execution.

```mermaid
flowchart TB
    subgraph "Backend System"
        Target["Target Interface"]
        CUDA["CUDA Backend"]
        ROCm["ROCm Backend"]
        Builder["Builder"]
        
        Target --> CUDA
        Target --> ROCm
        CUDA --> Builder
        ROCm --> Builder
        Builder --> CompiledLib["Compiled Library (.so)"]
    end
    
    AITemplateIR["AITemplate IR"] --> Target
    CompiledLib --> Runtime["AIT Runtime"]
    
    classDef interface fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef implementation fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class Target interface;
    class CUDA,ROCm implementation;
```

Sources:
- [python/aitemplate/backend/target.py]()
- [python/aitemplate/backend/cuda/target_def.py]()
- [python/aitemplate/backend/rocm/target_def.py]()
- [python/aitemplate/backend/builder.py]()

## Target Interface

The `Target` class serves as the base abstraction for all backend implementations, defining a common interface for hardware-specific code generation and compilation.

```mermaid
classDiagram
    class Target {
        +__init__(static_files_path)
        +__enter__()
        +__exit__()
        +current() static
        +template_path()
        +name()
        +cc()
        +compile_cmd(executable)
        +binary_compile_cmd()
        +src_extension()
        +dev_select_flag()
        +select_minimal_algo()
        +get_profile_cache()
        +query_profile_cache()
        +in_ci_env()
    }
    
    Target <|-- CUDA
    Target <|-- ROCM
    
    class CUDA {
        +_target_type = 1
        +_template_path
        +_arch
        +_compile_options
        +__enter__()
        +compile_cmd()
    }
    
    class ROCM {
        +_target_type = 2
        +_template_path
        +_arch
        +_compile_options
        +__enter__()
        +compile_cmd()
    }
```

The `Target` class implements a context manager pattern using `__enter__` and `__exit__` methods. When a target is activated within a context, it becomes the "current" target, accessible via the static `Target.current()` method.

Key methods of the Target interface include:

- **compile_cmd**: Generate compilation commands for the specific hardware
- **src_extension**: Provide the appropriate file extension for source files
- **dev_select_flag**: Control which device is used (e.g., `CUDA_VISIBLE_DEVICES`)
- **query_profile_cache**: Access cached kernel profiling results

Sources:
- [python/aitemplate/backend/target.py:54-514]()

## CUDA Backend

The CUDA Backend targets NVIDIA GPUs, providing specialized code generation and compilation for CUDA hardware. The CUDA backend is implemented in the `CUDA` class, which inherits from the `Target` base class.

```mermaid
flowchart TB
    subgraph "CUDA Backend"
        CUDATarget["CUDA Target"]
        TemplateFiles["CUTLASS Templates"]
        CompileOptions["Compiler Options"]
        ProfileCache["Profile Cache"]
        
        CUDATarget --> TemplateFiles
        CUDATarget --> CompileOptions
        CUDATarget --> ProfileCache
        CompileOptions --> NVCCCmd["NVCC Command"]
    end
    
    AITemplatePasses["AITemplate Graph Optimizations"] --> CUDATarget
    CUDATarget --> CUDALib["CUDA Library (.so)"]
```

### Key features of the CUDA backend:

1. **Architecture-specific compilation**: Supports different NVIDIA compute capabilities (e.g., SM80, SM90)
2. **CUTLASS integration**: Leverages NVIDIA's CUTLASS library for optimized tensor operations
3. **Customizable compilation options**: Exposes various compilation flags including optimization levels, fast math, and debug options

### CUDA backend initialization:

```python
# Create a CUDA target for SM80 architecture
cuda_target = CUDA(template_path=CUTLASS_PATH, arch="80")
```

The CUDA backend handles:
- Compiling source with appropriate flags for the GPU architecture
- Selecting optimized implementations of operations
- Managing host and device memory

Sources:
- [python/aitemplate/backend/cuda/target_def.py:51-242]()
- [python/aitemplate/backend/cuda/target_def.py:288-288]()
- [python/aitemplate/utils/environ.py:46-77]()

## ROCm Backend

The ROCm Backend targets AMD GPUs, providing specialized code generation and compilation for AMD hardware architectures. The ROCm backend is implemented in the `ROCM` class, which inherits from the `Target` base class.

```mermaid
flowchart TB
    subgraph "ROCm Backend"
        ROCMTarget["ROCM Target"]
        TemplateFiles["Composable Kernel Templates"]
        CompileOptions["Compiler Options"]
        ProfileCache["Profile Cache"]
        
        ROCMTarget --> TemplateFiles
        ROCMTarget --> CompileOptions
        ROCMTarget --> ProfileCache
        CompileOptions --> HIPCCCmd["HIPCC Command"]
    end
    
    AITemplatePasses["AITemplate Graph Optimizations"] --> ROCMTarget
    ROCMTarget --> ROCMLib["ROCm Library (.so)"]
```

### Key features of the ROCm backend:

1. **Architecture-specific compilation**: Supports different AMD architectures (e.g., GFX908, GFX90a)
2. **Composable Kernel integration**: Leverages AMD's Composable Kernel library for optimized tensor operations
3. **HIP programming model**: Utilizes the HIP programming model for AMD GPUs

### ROCm backend initialization:

```python
# Create a ROCm target for GFX908 architecture
rocm_target = ROCM(template_path=COMPOSABLE_KERNEL_PATH, arch="GFX908")
```

Sources:
- [python/aitemplate/backend/rocm/target_def.py:45-237]()
- [python/aitemplate/backend/rocm/target_def.py:350-351]()

## Builder System

The Builder system handles the compilation process, managing the generation of executable code from source files produced by the backends. It supports parallel compilation to speed up the build process.

```mermaid
flowchart TB
    subgraph "Builder System"
        BuilderClass["Builder Class"]
        TaskRunner["Task Runner"]
        Makefile["Makefile Generation"]
        BuildCache["Build Cache"]
        
        BuilderClass --> TaskRunner
        BuilderClass --> Makefile
        BuilderClass --> BuildCache
        
        TaskRunner --> CompileTasks["Parallel Compilation Tasks"]
        CompileTasks --> ObjectFiles["Object Files (.obj)"]
        ObjectFiles --> SharedLib["Shared Library (.so)"]
    end
    
    SourceFiles["Generated Source Files"] --> BuilderClass
    CudaBackend["CUDA Backend"] --> BuilderClass
    RocmBackend["ROCm Backend"] --> BuilderClass
```

The Builder system handles:

1. **Source compilation**: Compiles generated source code into object files
2. **Linking**: Creates shared libraries from object files
3. **Profiler execution**: Builds and runs kernel profilers to select optimal implementations
4. **Build caching**: Optimizes rebuild time by caching build artifacts

The Builder leverages the Target interface to determine the appropriate compilation commands for each platform, making it backend-agnostic.

```python
# Create a builder with 8 parallel jobs
builder = Builder(n_jobs=8, timeout=180)

# Build object files
builder.build_objs(file_pairs, cc_cmd)

# Build shared library
builder.build_so(target, objs)
```

Sources:
- [python/aitemplate/backend/builder.py:235-806]()
- [python/aitemplate/utils/environ.py:89-130]()

## Compilation Process

The compilation process translates AITemplate operations into hardware-specific code and compiles them into a shared library. The process involves several steps:

```mermaid
sequenceDiagram
    participant Compiler as AITemplate Compiler
    participant Target as Target Backend
    participant Builder as Builder System
    participant HW as Hardware Compiler (nvcc/hipcc)
    
    Compiler->>Target: Generate source code
    Target->>Target: Apply target-specific optimizations
    Target->>Builder: Source files with compilation options
    Builder->>Builder: Generate Makefile/build scripts
    Builder->>HW: Invoke compiler (parallel)
    HW->>Builder: Compiled objects
    Builder->>HW: Link objects
    HW->>Builder: Shared library
    Builder->>Compiler: Compiled model
```

### Key components in the compilation process:

1. **Compilation flags**: Target-specific compilation options that control optimization level, architecture, and features
2. **Build parallelism**: Parallel compilation to speed up build time
3. **Caching**: Support for caching previously built artifacts
4. **Profiler integration**: Building and running profilers to select optimal kernel implementations

Environment variables control various aspects of the compilation process, including:

| Environment Variable | Description | Default |
|----------------------|-------------|---------|
| `NUM_BUILDERS` | Number of parallel compilation jobs | Number of CPUs |
| `AIT_COMPILER_OPT` | Compiler optimization level | `-O3` |
| `AIT_CUDA_DEBUG_LEVEL` | CUDA debug information level | `0` (no debug info) |
| `AIT_NVCC_CCBIN` | NVCC host compiler path | (system default) |
| `AIT_USE_FAST_MATH` | Enable fast math operations | `1` (enabled) |
| `AIT_BUILD_CACHE_DIR` | Directory for caching build artifacts | Not set (disabled) |

Sources:
- [python/aitemplate/backend/builder.py:311-390]()
- [python/aitemplate/utils/environ.py:27-46]()
- [docs/source/reference/env.rst:9-43]()

## Device Functions

The backend system provides unified device functions that abstract hardware-specific operations, allowing the same code to work across different hardware platforms. These functions are implemented in platform-specific header files.

```mermaid
flowchart LR
    subgraph "Device Functions"
        CommonInterface["Common Interface"]
        CUDAImpl["CUDA Implementation"]
        ROCmImpl["ROCm Implementation"]
        
        CommonInterface --> CUDAImpl
        CommonInterface --> ROCmImpl
    end
    
    subgraph "Device Operations"
        MemoryOps["Memory Operations"]
        StreamOps["Stream Operations"]
        GraphOps["CUDA Graph Operations"]
        EventOps["Event Operations"]
    end
    
    CommonInterface --> MemoryOps
    CommonInterface --> StreamOps
    CommonInterface --> GraphOps
    CommonInterface --> EventOps
    
    AitRuntimeCode["AIT Runtime Code"] --- CommonInterface
```

The device functions include:

1. **Memory operations**: Allocation, deallocation, and copy operations for device memory
2. **Stream operations**: Creation, synchronization, and management of asynchronous execution streams
3. **CUDA Graph operations**: For capturing and replaying sequences of operations (CUDA only)
4. **Event operations**: For timing and synchronization

### Common interface in both backends:

```cpp
// Memory operations
DeviceError DeviceMalloc(Handle* dst, size_t size);
DeviceError DeviceMallocHost(Handle* dst, size_t size);
DeviceError FreeDeviceMemory(Handle src);
DeviceError CopyToDevice(Handle dst, const void* src, size_t size, StreamType stream);

// Stream operations
DeviceError StreamCreate(StreamType* stream, bool non_blocking);
DeviceError StreamSynchronize(StreamType stream);
DeviceError StreamDestroy(StreamType stream);

// Event operations
DeviceError CreateEvent(EventType* event, bool measure_time);
DeviceError EventRecord(EventType event, StreamType stream);
DeviceError EventSynchronize(EventType event);
```

These functions are mapped to their backend-specific implementations (CUDA or ROCm) at compile time.

Sources:
- [static/include/cuda_device_functions.h:34-425]()
- [static/include/rocm_device_functions.h:31-338]()

## Profile Caching System

The Backend System includes a profiling and caching mechanism that helps select the optimal implementation for each operation on specific hardware.

```mermaid
flowchart TD
    subgraph "Profiling System"
        ProfilerGen["Profiler Generator"]
        ProfileExec["Profiler Execution"]
        Cache["Profile Cache DB"]
        
        ProfilerGen --> ProfileExec
        ProfileExec --> Cache
        Cache --> QueryCache["Cache Query"]
    end
    
    Operator["Operator (GEMM, Conv, etc.)"] --> ProfilerGen
    QueryCache --> KernelSelect["Kernel Selection"]
    KernelSelect --> CodeGen["Code Generation"]
```

The profiling process:

1. **Generate profilers**: Creates small executables to benchmark different kernel implementations
2. **Run profilers**: Executes the profilers to measure performance
3. **Cache results**: Stores the optimal implementation in a cache database
4. **Query cache**: Selects the best implementation based on cached results

Environment variables control profiling behavior:

| Environment Variable | Description | Default |
|----------------------|-------------|---------|
| `CACHE_DIR` | Directory for profile cache | `~/.aitemplate` |
| `FLUSH_PROFILE_CACHE` | Force recreate the cache | `0` (disabled) |
| `DISABLE_PROFILER_CODEGEN` | Skip profiler generation | `0` (disabled) |
| `FORCE_PROFILE` | Always run profiling | `0` (disabled) |

Sources:
- [python/aitemplate/backend/target.py:299-421]()
- [docs/source/reference/env.rst:44-61]()

## Backend Extension

AITemplate's Backend System is designed to be extensible, allowing for new hardware targets to be added. To create a new backend, developers must:

1. Create a new class that inherits from the `Target` base class
2. Implement required methods such as `compile_cmd`, `src_extension`, etc.
3. Register the backend using the registry system

```python
# Example of registering a new backend
@registry.reg("new_backend.create_target")
def create_target(template_path, arch, **kwargs):
    return NewBackend(template_path=template_path, arch=arch, **kwargs)
```

Sources:
- [python/aitemplate/backend/cuda/target_def.py:613-615]()
- [python/aitemplate/backend/rocm/target_def.py:349-351]()

## Environment Variable Configuration

The Backend System's behavior can be customized through various environment variables that control compilation, optimization, and profiling. These variables provide fine-grained control over the build process without requiring code changes.

| Category | Environment Variable | Description |
|----------|----------------------|-------------|
| **Compilation** | `NUM_BUILDERS` | Number of parallel compilation jobs |
| | `AIT_COMPILER_OPT` | Compiler optimization level |
| | `AIT_NVCC_CCBIN` | NVCC host compiler path |
| | `AIT_CUDA_DEBUG_LEVEL` | Level of debug info (0-2) |
| | `AIT_ENABLE_PTXAS_INFO` | Enable verbose PTXAS output |
| **Optimization** | `AIT_USE_FAST_MATH` | Enable fast math operations |
| | `AIT_USE_TANH_FOR_SIGMOID` | Use tanh to approximate sigmoid |
| | `AIT_ENABLE_CUDA_LTO` | Enable Link Time Optimization |
| **Profiling** | `CACHE_DIR` | Profile cache directory |
| | `FLUSH_PROFILE_CACHE` | Force recreate the cache |
| | `FORCE_PROFILE` | Always run profiling |
| **Advanced** | `AIT_TIME_COMPILATION` | Time each compilation command |
| | `AIT_MULTISTREAM_MODE` | Enable multi-stream execution |
| | `AIT_ENABLE_STANDALONE` | Generate standalone executables |

Sources:
- [docs/source/reference/env.rst:9-79]()
- [python/aitemplate/utils/environ.py:27-304]()

## Debug Support

The Backend System includes features to help debug model execution and performance:

1. **Device property inspection**: Functions to query and display hardware capabilities
2. **Profiler annotations**: Support for inserting NVTX/ROCTx ranges for profiler visualization
3. **Standalone executable generation**: Creates executables that can run without Python

```mermaid
flowchart LR
    subgraph "Debug Facilities"
        PropertyInspection["Hardware Property Inspection"]
        ProfilerAnnotation["Profiler Annotations"]
        StandaloneExe["Standalone Executable Generation"]
        NanInfChecking["NaN/Inf Checking"]
    end
    
    DeviceCode["Device Code"] --> PropertyInspection
    ModelExecution["Model Execution"] --> ProfilerAnnotation
    BuildSystem["Build System"] --> StandaloneExe
    RuntimeChecks["Runtime Checks"] --> NanInfChecking
```

The `AITDebugSettings` class controls various debug options:

```python
debug_settings = AITDebugSettings(
    check_all_nan_and_inf=True,  # Check for NaN/Inf values
    check_all_outputs=True,      # Print tensor values
    gen_profiler_annotation=True, # Add profiler annotations
    gen_standalone=True          # Generate standalone executable
)
```

The standalone executable feature allows running and debugging models without Python dependencies.

Sources:
- [static/include/cuda_device_functions.h:87-228]()
- [static/include/rocm_device_functions.h:90-164]()
- [python/aitemplate/utils/debug_settings.py:15-47]()
- [static/csrc/standalone.cpp:17-29]()

---

