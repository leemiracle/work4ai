<!-- source: DeepWiki mcp.deepwiki.com · repo arrayfire/arrayfire · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CITATION.md](.github/CITATION.md)
- [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md)
- [README.md](README.md)
- [docs/details/image.dox](docs/details/image.dox)
- [docs/pages/README.md](docs/pages/README.md)
- [docs/pages/configuring_arrayfire_environment.md](docs/pages/configuring_arrayfire_environment.md)
- [docs/pages/debugging.md](docs/pages/debugging.md)
- [docs/pages/getting_started.md](docs/pages/getting_started.md)
- [docs/pages/gfor.md](docs/pages/gfor.md)
- [docs/pages/install.md](docs/pages/install.md)
- [docs/pages/jit.md](docs/pages/jit.md)
- [docs/pages/release_notes.md](docs/pages/release_notes.md)
- [docs/pages/timing.md](docs/pages/timing.md)
- [docs/pages/tutorials.md](docs/pages/tutorials.md)
- [docs/pages/unified_backend.md](docs/pages/unified_backend.md)
- [docs/pages/using_on_linux.md](docs/pages/using_on_linux.md)
- [docs/pages/using_on_osx.md](docs/pages/using_on_osx.md)
- [docs/pages/using_on_windows.md](docs/pages/using_on_windows.md)
- [examples/image_processing/confidence_connected_components.cpp](examples/image_processing/confidence_connected_components.cpp)
- [examples/unified/basic.cpp](examples/unified/basic.cpp)
- [include/af/defines.h](include/af/defines.h)
- [include/af/image.h](include/af/image.h)
- [include/af/traits.hpp](include/af/traits.hpp)
- [include/arrayfire.h](include/arrayfire.h)
- [test/regions.cpp](test/regions.cpp)

</details>



ArrayFire is a high-performance tensor library that provides a unified interface for parallel computing across multiple hardware architectures. This page gives a high-level overview of the ArrayFire system, its architecture, and its core components.

ArrayFire abstracts away the complexities of parallel programming by providing a high-level container object, the `af::array`, which represents data stored on various compute devices (CPU, GPU, FPGA, etc.). This abstraction allows developers to write massively parallel applications without needing to manage low-level device-specific optimizations.

For more specific information about building and using ArrayFire, see [Getting Started](#2.2), and for details about the specific backend implementations, see [Backends](#5).

## Key Features

- **Unified API**: Single API that works across CPU, CUDA, OpenCL, and oneAPI backends
- **High Performance**: Optimized operations with JIT compilation
- **Comprehensive Functionality**: Hundreds of functions for array manipulation, linear algebra, signal processing, statistics, and more
- **Multiple Data Types**: Support for floating point (f32, f64, f16), complex numbers, integers, and boolean values
- **Cross-platform**: Works on Windows, macOS, and Linux
- **Multiple Language Bindings**: C++, Python, Rust, and other languages
- **Visualization**: Built-in visualization through Forge

Sources: [README.md:4-40](), [docs/pages/README.md:8-50](), [arrayfire.h:10-27]()

## System Architecture Overview

```mermaid
graph TD
    subgraph "User Application"
        UserCode["User Code"]
    end

    subgraph "ArrayFire API Layer"
        API["C++/C API"]
        ArrayClass["af::array Class"]
        Functions["Mathematical Functions"]
    end

    subgraph "Backend Management"
        BackendMgr["AF_Backend_Manager"]
        DeviceMgr["Device_Manager"]
    end

    subgraph "Core Systems"
        JIT["JIT_Compilation_Engine"]
        MemMgr["Memory_Manager"]
    end

    subgraph "Backend Implementations"
        CPU["CPU Backend\n(libafcpu)"]
        CUDA["CUDA Backend\n(libafcuda)"]
        OpenCL["OpenCL Backend\n(libafopencl)"]
        OneAPI["oneAPI Backend\n(libafoneapi)"]
    end

    UserCode --> API
    API --> ArrayClass
    API --> Functions
    
    ArrayClass --> BackendMgr
    Functions --> BackendMgr
    
    BackendMgr --> CPU
    BackendMgr --> CUDA
    BackendMgr --> OpenCL
    BackendMgr --> OneAPI
    
    BackendMgr --- DeviceMgr
    
    CPU --> JIT
    CUDA --> JIT
    OpenCL --> JIT
    OneAPI --> JIT
    
    CPU --> MemMgr
    CUDA --> MemMgr
    OpenCL --> MemMgr
    OneAPI --> MemMgr
```

Sources: [README.md:32-41](), [docs/pages/unified_backend.md:8-10](), [docs/pages/getting_started.md:8-16]()

# The Array System

The fundamental data structure in ArrayFire is the `af::array` object, which is a multi-dimensional container that represents tensors in memory. This container abstracts the location and layout of data, allowing operations on the data regardless of the backend being used.

## Data Types

ArrayFire supports the following data types:

| Type | Description | Enum Value |
|------|-------------|------------|
| `f32` | 32-bit floating point | `f32` |
| `c32` | 32-bit complex floating point | `c32` |
| `f64` | 64-bit floating point | `f64` |
| `c64` | 64-bit complex floating point | `c64` |
| `f16` | 16-bit floating point | `f16` |
| `b8` | 8-bit boolean | `b8` |
| `s32` | 32-bit signed integer | `s32` |
| `u32` | 32-bit unsigned integer | `u32` |
| `s64` | 64-bit signed integer | `s64` |
| `u64` | 64-bit unsigned integer | `u64` |
| `s16` | 16-bit signed integer | `s16` |
| `u16` | 16-bit unsigned integer | `u16` |
| `s8` | 8-bit signed integer | `s8` |
| `u8` | 8-bit unsigned integer | `u8` |

Sources: [include/af/defines.h:210-233](), [include/af/traits.hpp:21-187](), [docs/pages/getting_started.md:17-36]()

## Array Creation and Manipulation

Arrays can be created in several ways:
- From host data (CPU memory)
- Using generators (random, constant, identity, etc.)
- From device pointers (GPU memory)
- Through mathematical operations on existing arrays

Arrays can be multidimensional (up to 4 dimensions) and support complex indexing, slicing, and manipulation operations.

```mermaid
graph TD
    subgraph "Array Creation Methods"
        Host["From Host Data\narray(dims, data)"]
        Device["From Device Pointers\narray(dims, device_ptr)"]
        Generators["Using Generators\nrandu(), constant(), identity()"]
        Operations["From Operations\nA + B, matmul(A, B)"]
    end

    subgraph "Array Structure"
        AFArray["af::array"]
        AFArray --> Dims["Dimensions\ndim4"]
        AFArray --> Type["Data Type\naf_dtype"]
        AFArray --> Data["Data Pointer"]
        AFArray --> Attrs["Attributes\n(sparse, etc.)"]
    end

    Host --> AFArray
    Device --> AFArray
    Generators --> AFArray
    Operations --> AFArray
```

Sources: [docs/pages/getting_started.md:45-76](), [include/af/defines.h:240-244]()

## Array Operations

ArrayFire provides hundreds of functions for array operations, organized into several categories:

- **Mathematical Operations**: Arithmetic, trigonometric, exponential, etc.
- **Linear Algebra**: Matrix multiplication, solvers, decompositions
- **Signal Processing**: FFT, convolution, filtering
- **Image Processing**: Transformations, filtering, morphology
- **Statistics**: Mean, median, standard deviation, etc.
- **Computer Vision**: Feature detection, image processing

All operations are executed in parallel on the selected backend and leverage the JIT compilation system for optimization.

Sources: [arrayfire.h:29-370](), [docs/pages/README.md:37-43]()

# Backend System

ArrayFire supports multiple computation backends, each targeting different hardware and programming models:

## Backend Types

- **CPU Backend (libafcpu)**: Utilizes multi-threading on CPU cores
- **CUDA Backend (libafcuda)**: For NVIDIA GPUs using CUDA
- **OpenCL Backend (libafopencl)**: For various devices supporting OpenCL
- **oneAPI Backend (libafoneapi)**: For Intel GPUs and other devices

```mermaid
graph TD
    subgraph "Backend Selection & Management"
        UB["Unified Backend (libaf)"]
        BackendMgr["Backend Manager"]
        SymbolMgr["AFSymbolManager"]
    end

    subgraph "Backend Libraries"
        CPU["libafcpu"]
        CUDA["libafcuda"]
        OpenCL["libafopencl"]
        OneAPI["libafoneapi"]
    end

    subgraph "Hardware Targets"
        CPUHardware["CPU Cores\nMKL/FFTW/LAPACK"]
        CUDAHardware["NVIDIA GPUs\ncuBLAS/cuFFT/cuSolver"]
        OpenCLHardware["OpenCL Devices\nclBLAS/clFFT"]
        OneAPIHardware["Intel GPUs/FPGAs\nSYCL/oneAPI"]
    end

    UB --> BackendMgr
    BackendMgr --> SymbolMgr
    SymbolMgr --> CPU
    SymbolMgr --> CUDA
    SymbolMgr --> OpenCL
    SymbolMgr --> OneAPI
    
    CPU --> CPUHardware
    CUDA --> CUDAHardware
    OpenCL --> OpenCLHardware
    OneAPI --> OneAPIHardware
```

Sources: [docs/pages/unified_backend.md:8-36](), [include/af/defines.h:414-422]()

## Unified Backend

The Unified Backend (introduced in ArrayFire 3.2) allows applications to select or switch between backends at runtime. It provides a consistent interface regardless of the underlying hardware.

When using the Unified Backend:
- Link against `libaf` (instead of specific backend libraries)
- Dynamically loads available backends at runtime
- Default backend priority: CUDA → oneAPI → OpenCL → CPU
- Can switch backends using `af::setBackend(AF_BACKEND_*)` function

```cpp
// Example of switching backends at runtime
af::setBackend(AF_BACKEND_CUDA);    // Use CUDA
// ... perform operations ...

af::setBackend(AF_BACKEND_OPENCL);  // Switch to OpenCL
// ... perform operations ...
```

Sources: [docs/pages/unified_backend.md:1-110](), [examples/unified/basic.cpp:35-66]()

# JIT Compilation System

ArrayFire employs a Just-In-Time (JIT) compilation system that optimizes elementwise operations by fusing multiple operations into a single kernel.

## How JIT Works

1. Creates an Abstract Syntax Tree (AST) for operation sequences
2. Defers execution until results are needed (lazy evaluation)
3. Fuses multiple operations into a single kernel
4. Compiles and executes optimized kernels at runtime

```mermaid
flowchart TD
    subgraph "JIT Compilation Flow"
        Op1["Array Operation 1"] --> JN1["JIT Node 1"]
        Op2["Array Operation 2"] --> JN2["JIT Node 2"]
        Op3["Array Operation 3"] --> JN3["JIT Node 3"]
        
        JN1 --> AST["JIT Abstract Syntax Tree"]
        JN2 --> AST
        JN3 --> AST
        
        AST --> Analysis["Tree Analysis"]
        Analysis --> Decision{"Compile Now?"}
        Decision -->|"Yes"| CodeGen["Code Generation"]
        Decision -->|"No"| Store["Store Tree for Later"]
        Store -->|"Later eval()"| CodeGen
        
        CodeGen -->|"CUDA Backend"| NVRTC["NVRTC Compilation"]
        CodeGen -->|"OpenCL Backend"| CLRT["OpenCL Runtime Compilation"]
        CodeGen -->|"CPU Backend"| CPUGen["CPU Template Instantiation"]
        CodeGen -->|"oneAPI Backend"| OneAPIGen["SYCL Compilation"]
        
        NVRTC --> Execute["Execute Kernel"]
        CLRT --> Execute
        CPUGen --> Execute
        OneAPIGen --> Execute
        
        Execute --> Result["Result Array"]
    end
```

## Benefits of JIT

- **Reduced kernel launches**: Fewer function calls means less overhead
- **Improved cache utilization**: Better data locality and reuse
- **Reduced memory allocation**: Fewer temporary buffers required
- **Avoiding unnecessary computations**: Only compute what's needed
- **Cross-function optimization**: Works across function boundaries

Sources: [docs/pages/jit.md:1-45](), [docs/pages/getting_started.md:114-128]()

# Memory Management

ArrayFire uses a sophisticated memory management system to efficiently handle allocation and deallocation of device memory.

## Memory Manager Features

- **Custom Memory Managers**: Allows plugging in specialized memory managers
- **Caching Allocator**: Reuses previously allocated memory blocks
- **Garbage Collection**: Automatically frees memory when not in use
- **Device Memory API**: Exposes low-level memory control functions
- **Configurable Behavior**: Tunable via environment variables

```mermaid
graph TD
    subgraph "Memory Manager Architecture"
        API["Memory Manager API"]
        Payload["Manager Payload"]
        NativeInterface["Native Memory Interface"]
    end

    subgraph "Memory Operations"
        Alloc["Allocate Memory\naf_alloc*"]
        Free["Free Memory\naf_free*"]
        Pinned["Pinned Memory"]
        Unified["Unified Memory"]
    end

    subgraph "Backend-Specific Memory"
        CPUMem["CPU Memory Manager"]
        CUDAMem["CUDA Memory Manager"]
        OpenCLMem["OpenCL Memory Manager"]
        OneAPIMem["oneAPI Memory Manager"]
    end

    API --> Payload
    API --> NativeInterface
    
    NativeInterface --> Alloc
    NativeInterface --> Free
    NativeInterface --> Pinned
    NativeInterface --> Unified
    
    Alloc --> CPUMem
    Alloc --> CUDAMem
    Alloc --> OpenCLMem
    Alloc --> OneAPIMem
    
    Free --> CPUMem
    Free --> CUDAMem
    Free --> OpenCLMem
    Free --> OneAPIMem
```

## Environment Variables for Memory

Several environment variables control the memory management behavior:

| Variable | Description |
|----------|-------------|
| `AF_MEM_DEBUG` | Disables caching when set to 1 |
| `AF_MAX_BUFFERS` | Maximum buffers before garbage collection (default: 1000) |
| `AF_TRACE=mem` | Logs memory operations to console |

Sources: [arrayfire.h:101-156](), [docs/pages/configuring_arrayfire_environment.md:155-206]()

# Build System and Dependencies

ArrayFire uses CMake as its primary build system and manages its dependencies through a combination of built-in modules and external package managers.

## Component Libraries

ArrayFire is composed of several libraries:

- **libaf**: Unified backend interface
- **libafcpu**: CPU backend implementation
- **libafcuda**: CUDA backend implementation
- **libafopencl**: OpenCL backend implementation
- **libafoneapi**: oneAPI backend implementation
- **libforge**: Visualization library

## Third-Party Dependencies

Different backends have different dependencies:

- **CPU Backend**: BLAS, LAPACK, FFTW or Intel MKL
- **CUDA Backend**: CUDA Toolkit, cuBLAS, cuFFT, cuSolver, NVRTC
- **OpenCL Backend**: OpenCL runtime, clBLAS/CLBlast, clFFT
- **oneAPI Backend**: oneAPI Base Toolkit, SYCL runtime
- **Common**: FreeImage (for image I/O), Forge (for visualization)

Sources: [docs/pages/install.md:1-128](), [docs/pages/using_on_linux.md:1-144](), [docs/pages/using_on_windows.md:1-151](), [docs/pages/using_on_osx.md:1-108]()

# Development Tools

ArrayFire provides several tools and configurations to help with development and debugging.

## Configuration and Environment Variables

Various environment variables control ArrayFire's behavior:

| Variable | Purpose |
|----------|---------|
| `AF_PRINT_ERRORS` | More verbose error messages |
| `AF_TRACE` | Logging for JIT, memory, platform, unified backend |
| `AF_JIT_KERNEL_TRACE` | Outputs generated kernel code |
| `AF_DISABLE_GRAPHICS` | Disables window creation for headless systems |
| `AF_SYNCHRONOUS_CALLS` | Forces synchronous execution |

## Debugging Techniques

- **af_print()**: Print array contents to console
- **af_print_mem_info()**: Show memory usage information
- **af::timer**: Timing functions for performance measurement

## Profiling and Optimization

- **JIT Kernel Caching**: Speeds up repeated kernel executions
- **Memory Pressure Controls**: Tune memory management behavior
- **Backend Selection**: Choose optimal backend for workload
- **Vectorization**: Using array operations instead of loops
- **GFOR**: Parallel for-loops for independent iterations

Sources: [docs/pages/configuring_arrayfire_environment.md:9-275](), [docs/pages/debugging.md:1-30](), [docs/pages/timing.md:1-30](), [docs/pages/gfor.md:1-65]()

# Conclusion

ArrayFire provides a comprehensive, high-performance computing library with a unified interface across multiple hardware platforms. Its architecture balances ease of use with performance through features like JIT compilation, intelligent memory management, and backend abstraction.

By understanding the overview of these systems, developers can more effectively use ArrayFire in their applications and know where to look for more detailed information on specific components.

For further information, refer to the specialized documentation on [Array and Matrix Manipulation](#2.3), [JIT Compilation](#2.3), [Unified Backend](#5), or [specific backend implementations](#5.1-5.4).

---

