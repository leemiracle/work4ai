# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md)
- [README.md](README.md)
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
- [examples/unified/basic.cpp](examples/unified/basic.cpp)
- [src/backend/common/jit/BufferNodeBase.hpp](src/backend/common/jit/BufferNodeBase.hpp)
- [src/backend/common/jit/NaryNode.hpp](src/backend/common/jit/NaryNode.hpp)
- [src/backend/common/jit/Node.cpp](src/backend/common/jit/Node.cpp)
- [src/backend/common/jit/Node.hpp](src/backend/common/jit/Node.hpp)
- [src/backend/common/jit/ScalarNode.hpp](src/backend/common/jit/ScalarNode.hpp)
- [src/backend/common/jit/ShiftNodeBase.hpp](src/backend/common/jit/ShiftNodeBase.hpp)
- [src/backend/cpu/jit/BinaryNode.hpp](src/backend/cpu/jit/BinaryNode.hpp)
- [src/backend/cpu/jit/BufferNode.hpp](src/backend/cpu/jit/BufferNode.hpp)
- [src/backend/cpu/jit/Node.hpp](src/backend/cpu/jit/Node.hpp)
- [src/backend/cpu/jit/ScalarNode.hpp](src/backend/cpu/jit/ScalarNode.hpp)
- [src/backend/cpu/jit/UnaryNode.hpp](src/backend/cpu/jit/UnaryNode.hpp)
- [src/backend/cuda/jit.cpp](src/backend/cuda/jit.cpp)
- [src/backend/opencl/jit.cpp](src/backend/opencl/jit.cpp)

</details>



## Purpose and Scope

This document describes the overall system architecture of ArrayFire, detailing how the library is organized and how its components interact. It covers the layered design, backend abstraction, array representation, memory management, and Just-In-Time (JIT) compilation systems that enable ArrayFire to deliver high-performance computation across multiple hardware platforms.

For specific details about the backend implementations, see [Backends](#5). For information about ArrayFire's build system, see [Build System](#3).

## High-Level Architecture

```mermaid
flowchart TD
    User["User Application"] --> |"Uses"| API["ArrayFire API"]
    
    subgraph "API Layer"
        API --> CPP["C++ API"]
        API --> C["C API"]
        API --> ErrorHandling["Error Handling"]
    end
    
    subgraph "Backend Selection"
        CPP --> Unified["Unified Backend"]
        C --> Unified
        Unified --> |"Dynamic Dispatch"| BackendMgr["Backend Manager"]
    end
    
    subgraph "Core Components"
        Array["af::array / af_array System"]
        JIT["JIT Compilation Engine"]
        MemoryMgr["Memory Management"]
        DeviceMgr["Device Management"]
    end
    
    subgraph "Backends"
        BackendMgr --> CPU["CPU Backend"]
        BackendMgr --> CUDA["CUDA Backend"]
        BackendMgr --> OpenCL["OpenCL Backend"]
        BackendMgr --> OneAPI["OneAPI Backend"]
    end
    
    CPU --> Array
    CUDA --> Array
    OpenCL --> Array
    OneAPI --> Array
    
    CPU --> JIT
    CUDA --> JIT
    OpenCL --> JIT
    OneAPI --> JIT
    
    Array --> MemoryMgr
    Array --> DeviceMgr
```

Sources:
- [README.md:32-41]()
- [docs/pages/README.md:63-76]()
- [docs/pages/unified_backend.md:9-11]()

The architecture shown above illustrates how ArrayFire provides a unified interface to access different computational backends. The system is designed to abstract away the complexities of parallel programming, allowing users to focus on their algorithms rather than the underlying hardware details.

## Backend System

```mermaid
flowchart TD
    subgraph "Unified Backend API"
        Unified["af::setBackend() / Unified Backend"]
        SymbolMgr["AFSymbolManager"]
    end
    
    Unified --> SymbolMgr
    SymbolMgr --> |"Dynamic Loading"| BackendLibs["Backend Libraries"]
    
    subgraph "Backend Libraries"
        BackendLibs --> CPU["libafcpu"]
        BackendLibs --> CUDA["libafcuda"]
        BackendLibs --> OpenCL["libafopencl"]
        BackendLibs --> OneAPI["libafoneapi"]
    end
    
    subgraph "Device Managers"
        CPU --> CPUDevMgr["CPU Device Manager"]
        CUDA --> CUDADevMgr["CUDA Device Manager"]
        OpenCL --> OCLDevMgr["OpenCL Device Manager"]
        OneAPI --> OneAPIDevMgr["OneAPI Device Manager"]
    end
    
    subgraph "Hardware Resources"
        CPUDevMgr --> CPUHardware["CPU Cores"]
        CUDADevMgr --> CUDALibs["CUDA Libraries"]
        CUDADevMgr --> NVGPUs["NVIDIA GPUs"]
        OCLDevMgr --> OCLPlatforms["OpenCL Platforms"]
        OCLDevMgr --> GPUs["GPUs / Accelerators"]
        OneAPIDevMgr --> IntelDevices["Intel GPUs/FPGAs"]
    end
    
    CUDALibs --> cuBLAS["cuBLAS"]
    CUDALibs --> cuFFT["cuFFT"]
    CUDALibs --> cuSolver["cuSolver"]
    CUDALibs --> cuDNN["cuDNN"]
    
    OCLPlatforms --> clBLAS["clBLAS/CLBlast"]
    OCLPlatforms --> clFFT["clFFT"]
    
    CPUHardware --> MKL["Intel MKL"]
    CPUHardware --> FFTW["FFTW"]
    CPUHardware --> LAPACK["LAPACK/CBLAS"]
```

Sources:
- [docs/pages/unified_backend.md:25-43]()
- [docs/pages/configuring_arrayfire_environment.md:31-79]()

The backend system enables ArrayFire to support multiple compute architectures through a unified API. Key components include:

1. **Unified Backend**: Provides a runtime-selectable interface to different backends using `af::setBackend()`. It dynamically loads the appropriate backend library based on priority (CUDA → oneAPI → OpenCL → CPU).

2. **Backend Manager**: Handles the dynamic loading and initialization of backend libraries.

3. **Backend Libraries**: Separate libraries for each supported compute architecture:
   - `libafcpu.so`: CPU backend
   - `libafcuda.so`: CUDA backend for NVIDIA GPUs
   - `libafopencl.so`: OpenCL backend for various devices
   - `libafoneapi.so`: oneAPI backend for Intel devices

4. **Device Managers**: Each backend has its device manager that abstracts hardware-specific details:
   - Enumeration of available devices
   - Device selection and context management
   - Memory allocation and management
   - Integration with platform-specific libraries

## Array System and JIT Architecture

```mermaid
flowchart TD
    User["User Code"] --> |"Creates"| AFArray["af::array / af_array"]
    
    subgraph "Array Operations"
        AFArray --> Indexing["Indexing"]
        AFArray --> Arithmetic["Arithmetic Ops"]
        AFArray --> LinearAlg["Linear Algebra"]
        AFArray --> Signal["Signal Processing"]
        AFArray --> Image["Image Processing"]
    end
    
    subgraph "Backend Arrays"
        AFArray --> CPUArray["CPU::Array<T>"]
        AFArray --> CUDAArray["CUDA::Array<T>"]
        AFArray --> OpenCLArray["OpenCL::Array<T>"]
        AFArray --> OneAPIArray["OneAPI::Array<T>"]
    end
    
    subgraph "JIT System"
        Arithmetic --> JITNode["JIT Nodes"]
        LinearAlg --> JITNode
        Signal --> JITNode
        Image --> JITNode
        
        JITNode --> BufferNode["BufferNode"]
        JITNode --> ScalarNode["ScalarNode"]
        JITNode --> BinaryNode["BinaryNode/UnaryNode"]
        JITNode --> NaryNode["NaryNode"]
        JITNode --> ShiftNode["ShiftNode"]
        
        BufferNode --> TreeEval["Tree Evaluation"]
        ScalarNode --> TreeEval
        BinaryNode --> TreeEval
        NaryNode --> TreeEval
        ShiftNode --> TreeEval
        
        TreeEval --> Kernel["Generated Kernel"]
    end
    
    subgraph "Memory Management"
        CPUArray --> CPUMem["CPU Memory Manager"]
        CUDAArray --> CUDAMem["CUDA Memory Manager"]
        OpenCLArray --> OCLMem["OpenCL Memory Manager"]
        OneAPIArray --> OneAPIMem["OneAPI Memory Manager"]
        
        CPUMem --> |"Manages"| HostMem["Host Memory"]
        CUDAMem --> |"Manages"| DeviceMem["Device Memory"]
        OCLMem --> |"Manages"| CLMem["CL Memory"]
        OneAPIMem --> |"Manages"| SYCLMem["SYCL Memory"]
    end
    
    Kernel --> DeviceExecution["Execute on Device"]
    DeviceExecution --> AFArray
```

Sources:
- [src/backend/common/jit/Node.hpp:128-324]()
- [src/backend/common/jit/BufferNodeBase.hpp:23-122]()
- [src/backend/common/jit/ShiftNodeBase.hpp:26-126]()
- [src/backend/common/jit/NaryNode.hpp:27-139]()
- [src/backend/common/jit/ScalarNode.hpp:22-94]()
- [src/backend/cuda/jit.cpp:319-546]()
- [src/backend/opencl/jit.cpp:272-496]()
- [docs/pages/jit.md:9-17]()

The array system is the core abstraction in ArrayFire, providing a high-level container for data that can be transparently operated on by various backends. The JIT system optimizes operations through kernel fusion and code generation.

### Array Representation

The `af::array` (C++ API) and `af_array` (C API) provide unified interfaces to backend-specific array implementations. Key features include:

- Multiple data type support (floating point, integer, boolean, complex)
- Multi-dimensional array support (up to 4 dimensions)
- Backend-specific array implementations that map to appropriate memory spaces
- Copy-on-write semantics to minimize memory usage and data transfer

### JIT Node Hierarchy

ArrayFire uses a tree-based representation for operations, where each node in the tree represents an operation or data:

1. **Node**: The base class for all nodes, providing common functionality.
   - Tracks children nodes, data type, height in the tree
   - Generates GPU kernel code for the operation

2. **BufferNode**: Represents input/output data with memory allocation.
   - Contains pointers to device memory
   - Manages dimensions and strides

3. **ScalarNode**: Represents constant scalar values.
   - Contains a single value of a specific type

4. **BinaryNode/UnaryNode**: Represents operations with one or two inputs.
   - Arithmetic operations, mathematical functions
   - Comparison operators

5. **NaryNode**: Represents operations with multiple inputs.
   - Implements general operations on multiple inputs

6. **ShiftNode**: Special node for handling array indexing.
   - Manages dimension shifts in data access

### JIT Compilation Process

The JIT system evaluates operations lazily:

1. Operations are recorded as nodes in an expression tree
2. When a result is needed, nodes are evaluated:
   - Tree is analyzed for optimization opportunities
   - A single kernel is generated from the entire tree
   - The kernel is compiled on-the-fly
   - The kernel is executed on the device
   - Results are stored back in memory

3. Optimizations include:
   - Kernel fusion to reduce memory I/O
   - Elimination of temporary arrays
   - Reuse of common subexpressions
   - Avoidance of unnecessary computations

## Memory Management

```mermaid
flowchart LR
    subgraph "Memory API"
        Alloc["af::alloc()"]
        Free["af::free()"]
        User["User Custom Memory Manager"]
    end
    
    subgraph "Memory Manager"
        MemMgr["MemoryManager"]
        MemoryStates["Memory States"]
        
        subgraph "Pools"
            NormalPool["Normal Pool"]
            PinnedPool["Pinned Pool"]
        end
        
        GC["Garbage Collection"]
        Lockless["Lock-less Allocations"]
    end
    
    subgraph "Backend Memory"
        CUDAMem["cudaMalloc/cudaFree"]
        CLMem["clCreateBuffer/clReleaseMemObject"]
        CPUMem["malloc/free"]
        OneAPIMem["sycl::malloc_device/free"]
    end
    
    Alloc --> MemMgr
    Free --> MemMgr
    User --> MemMgr
    
    MemMgr --> MemoryStates
    MemMgr --> NormalPool
    MemMgr --> PinnedPool
    MemMgr --> GC
    MemMgr --> Lockless
    
    NormalPool --> CUDAMem
    NormalPool --> CLMem
    NormalPool --> CPUMem
    NormalPool --> OneAPIMem
    
    PinnedPool --> CUDAMem
    PinnedPool --> CLMem
    PinnedPool --> CPUMem
    PinnedPool --> OneAPIMem
```

Sources:
- [docs/pages/release_notes.md:313-314]()
- [docs/pages/configuring_arrayfire_environment.md:155-205]()

ArrayFire's memory management system is designed to minimize allocation overhead and optimize memory usage across operations:

1. **Memory Manager**: Provides an abstraction layer over device-specific memory allocations.
   - Customizable via environment variables
   - Can be replaced with user-defined memory managers

2. **Memory Pooling**: Reuses previously allocated memory to avoid the overhead of device allocations.
   - Normal pool for regular device memory
   - Pinned pool for host-device shared memory

3. **Garbage Collection**: Automatically frees unused memory when certain thresholds are reached.
   - Controlled by environment variables like `AF_MAX_BUFFERS`
   - Triggered by memory pressure

4. **Thread Safety**: Ensures that memory operations are safe in multi-threaded environments.
   - Lock-less allocations for high-performance

5. **Memory Monitoring**: Provides tools to track memory usage.
   - `af_print_mem_info()` function
   - Memory logging with `AF_TRACE=mem`

## JIT Compilation Flow

```mermaid
flowchart TD
    subgraph "JIT Compilation Process"
        direction LR
        Op1["Array Operation 1"] --> JN1["JIT Node 1"]
        Op2["Array Operation 2"] --> JN2["JIT Node 2"]
        Op3["Array Operation 3"] --> JN3["JIT Node 3"]
        
        JN1 --> AST["JIT Abstract Syntax Tree"]
        JN2 --> AST
        JN3 --> AST
        
        AST --> |"eval() called"| Analysis["Tree Analysis"]
        Analysis --> |"Heuristics"| Decision{"Compile Now?"}
        Decision --> |"Yes"| CodeGen["Code Generation"]
        Decision --> |"No"| Store["Store Tree for Later"]
        Store --> |"Later eval()"| CodeGen
        
        CodeGen --> |"CUDA Backend"| NVRTC["NVRTC Compilation"]
        CodeGen --> |"OpenCL Backend"| CLRT["OpenCL Runtime Compilation"]
        CodeGen --> |"CPU Backend"| CPUGen["CPU Template Instantiation"]
        CodeGen --> |"OneAPI Backend"| OneAPIGen["SYCL Compilation"]
        
        NVRTC --> |"Execute"| Result["Result Array"]
        CLRT --> |"Execute"| Result
        CPUGen --> |"Execute"| Result
        OneAPIGen --> |"Execute"| Result
    end
    
    subgraph "JIT Cache"
        Cache["Kernel Cache"]
        NVRTC -.-> |"Store"| Cache
        CLRT -.-> |"Store"| Cache
        CodeGen -.-> |"Lookup"| Cache
    end
```

Sources:
- [src/backend/cuda/jit.cpp:67-318]()
- [src/backend/opencl/jit.cpp:65-270]()
- [docs/pages/jit.md:9-102]()
- [docs/pages/configuring_arrayfire_environment.md:243-267]()

The JIT compilation process transforms high-level array operations into optimized device kernels:

1. **Operation Recording**: When array operations are performed, they are recorded in a tree structure rather than executed immediately.
   - Each operation creates appropriate nodes (BinaryNode, UnaryNode, etc.)
   - Nodes are linked to form an Abstract Syntax Tree (AST)

2. **Compilation Triggers**: The AST is compiled into a device kernel when:
   - `eval()` is explicitly called
   - A non-JIT operation requires the result
   - The tree exceeds height thresholds (controlled by `AF_*_MAX_JIT_LEN` environment variables)
   - Memory pressure requires evaluation

3. **Code Generation**: The AST is converted to device-specific code:
   - CUDA: Uses NVRTC (Runtime Compilation)
   - OpenCL: Uses runtime compilation
   - CPU: Uses template instantiation
   - OneAPI: Uses SYCL compilation

4. **Kernel Caching**: Generated kernels are cached:
   - In-memory cache for the current session
   - On-disk cache for subsequent runs (controlled by `AF_JIT_KERNEL_CACHE_DIRECTORY`)

5. **Kernel Execution**: The compiled kernel is executed on the appropriate device.
   - Results are stored in device memory
   - Memory manager handles allocation of result arrays

## Integration with Hardware Libraries

ArrayFire leverages platform-specific libraries to achieve optimal performance for common operations:

| Backend | Libraries | Operations |
|---------|-----------|------------|
| CPU     | Intel MKL, FFTW, LAPACK/CBLAS | BLAS, FFT, linear algebra |
| CUDA    | cuBLAS, cuFFT, cuSolver, cuDNN | BLAS, FFT, linear algebra, deep learning |
| OpenCL  | clBLAS/CLBlast, clFFT | BLAS, FFT |
| OneAPI  | oneMKL, oneDNN | BLAS, FFT, deep learning |

Sources:
- [docs/pages/README.md:63-76]()
- [docs/pages/release_notes.md:126-132]()

## Conclusion

ArrayFire's architecture enables high-performance computation across diverse hardware platforms through:

1. A unified API that abstracts hardware differences
2. A flexible backend system supporting multiple hardware types
3. An efficient array representation for multi-dimensional data
4. A powerful JIT compilation system that optimizes operations
5. A sophisticated memory management system that minimizes overhead

This layered architecture allows ArrayFire to deliver performance while maintaining ease of use, enabling developers to write high-level code that efficiently utilizes parallel computing resources.

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/details/backend.dox](docs/details/backend.dox)
- [include/af/backend.h](include/af/backend.h)
- [include/af/device.h](include/af/device.h)
- [src/api/c/device.cpp](src/api/c/device.cpp)
- [src/api/c/memory.cpp](src/api/c/memory.cpp)
- [src/api/cpp/device.cpp](src/api/cpp/device.cpp)
- [src/api/unified/device.cpp](src/api/unified/device.cpp)
- [src/backend/cpu/memory.cpp](src/backend/cpu/memory.cpp)
- [src/backend/cpu/memory.hpp](src/backend/cpu/memory.hpp)
- [src/backend/cuda/memory.cpp](src/backend/cuda/memory.cpp)
- [src/backend/cuda/memory.hpp](src/backend/cuda/memory.hpp)
- [src/backend/opencl/memory.cpp](src/backend/opencl/memory.cpp)
- [src/backend/opencl/memory.hpp](src/backend/opencl/memory.hpp)

</details>



The Backend System in ArrayFire provides an abstraction layer that enables code to run on multiple hardware platforms without modifications. It handles backend detection, initialization, selection, device management, and memory operations across CPUs, NVIDIA GPUs (via CUDA), various accelerators (via OpenCL), and Intel GPUs (via OneAPI).

For information about the Array System built on top of this backend infrastructure, see [Array System](#2.2). For details about the JIT compilation system that works with the backends, see [JIT Compilation](#2.3).

## Backend Architecture

The Backend System consists of several key components:

1. **Backend Selection**: Mechanisms for detecting, loading, and switching between hardware backends
2. **Device Management**: Functions for discovering, enumerating, and managing devices
3. **Memory Management**: Systems for allocating, deallocating, and managing memory on different hardware
4. **Backend Abstraction**: Common interfaces implemented by each backend to ensure consistent behavior

### Backend System Architecture Diagram

```mermaid
graph TD
    User["User Application"] --> |"Uses"| API["ArrayFire API"]
    
    subgraph "Unified Backend"
        API --> |"Dynamic Dispatch"| BackendMgr["Backend Manager"]
        BackendMgr --> SymbolMgr["AFSymbolManager"]
    end
    
    SymbolMgr --> |"Loads"| CPULib["libafcpu"]
    SymbolMgr --> |"Loads"| CUDALib["libafcuda"]
    SymbolMgr --> |"Loads"| OpenCLLib["libafopencl"]
    SymbolMgr --> |"Loads"| OneAPILib["libafoneapi"]
    
    CPULib --> CPUBackend["CPU Backend"]
    CUDALib --> CUDABackend["CUDA Backend"]
    OpenCLLib --> OpenCLBackend["OpenCL Backend"]
    OneAPILib --> OneAPIBackend["OneAPI Backend"]
    
    CPUBackend --> CPUDevMgr["CPU Device Manager"]
    CUDABackend --> CUDADevMgr["CUDA Device Manager"]
    OpenCLBackend --> OpenCLDevMgr["OpenCL Device Manager"]
    OneAPIBackend --> OneAPIDevMgr["OneAPI Device Manager"]
    
    CPUDevMgr --> CPUMemMgr["CPU Memory Manager"]
    CUDADevMgr --> CUDAMemMgr["CUDA Memory Manager"]
    OpenCLDevMgr --> OpenCLMemMgr["OpenCL Memory Manager"]
    OneAPIDevMgr --> OneAPIMemMgr["OneAPI Memory Manager"]
```

Sources: [src/api/unified/device.cpp]()

## Backend Selection and Management

ArrayFire supports multiple computational backends, each optimized for different hardware platforms. The backend system allows users to select and switch between these backends at runtime.

### Available Backends

ArrayFire supports the following backends:

| Backend | Description | Enum Value |
|---------|-------------|------------|
| CPU | For multi-core CPU computation | `AF_BACKEND_CPU` |
| CUDA | For NVIDIA GPU computation | `AF_BACKEND_CUDA` |
| OpenCL | For cross-platform GPU and accelerator computation | `AF_BACKEND_OPENCL` |
| OneAPI | For Intel GPU computation (experimental) | `AF_BACKEND_ONEAPI` |
| Default | Uses the first available backend (CUDA > OpenCL > CPU) | `AF_BACKEND_DEFAULT` |

Sources: [include/af/backend.h]()

### Unified Backend Implementation

ArrayFire provides a unified backend that dynamically loads the specific backend libraries (`libafcpu`, `libafcuda`, `libafopencl`, `libafoneapi`) based on availability and user selection. The `AFSymbolManager` class is responsible for loading and managing these backend libraries.

When functions like `af_set_backend()` are called, the unified backend delegates the operation to the appropriate backend implementation.

```cpp
// Example of backend selection
af::setBackend(AF_BACKEND_CUDA);
// or
af_set_backend(AF_BACKEND_OPENCL);
```

Sources: [src/api/unified/device.cpp:14-29](), [src/api/c/device.cpp:57-66]()

### Backend Detection and Selection

The available backends can be queried and selected using the following functions:

```cpp
// Get the number of available backends
unsigned numBackends = af::getBackendCount();

// Get a flag indicating which backends are available
int availBackends = af::getAvailableBackends();
bool hasCuda = availBackends & AF_BACKEND_CUDA;

// Get the active backend
af::Backend activeBackend = af::getActiveBackend();
```

Sources: [src/api/c/device.cpp:67-110]()

### Backend and Device Flow

The following diagram illustrates the flow of backend selection and device operations:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant AF as "ArrayFire API"
    participant BM as "Backend Manager"
    participant Backend as "Selected Backend"
    
    User->>AF: af_init()
    AF->>BM: Initialize backends
    BM->>BM: Detect available backends
    
    User->>AF: af_set_backend(backend)
    AF->>BM: Set active backend
    
    User->>AF: af_get_device_count()
    AF->>Backend: getDeviceCount()
    Backend-->>AF: device count
    AF-->>User: device count
    
    User->>AF: af_set_device(device)
    AF->>Backend: setDevice(device)
    
    User->>AF: create array
    AF->>Backend: allocate memory
    Backend-->>AF: array with backend and device info
    AF-->>User: array
```

Sources: [src/api/c/device.cpp:112-158](), [src/api/c/device.cpp:211-252]()

## Device Management

The Backend System handles device management across different backends, providing a consistent interface for device operations.

### Device Discovery and Enumeration

ArrayFire automatically discovers and enumerates available devices for the active backend:

```cpp
// Get the number of devices for the active backend
int numDevices = af::getDeviceCount();
```

Each backend has its own device enumeration implementation:
- CPU backend typically reports a single device
- CUDA backend reports all available NVIDIA GPUs
- OpenCL backend reports all available OpenCL devices
- OneAPI backend reports all available Intel GPUs

Sources: [src/api/c/device.cpp:211-218]()

### Device Selection

Devices can be selected and queried:

```cpp
// Set the active device to device 1
af::setDevice(1);

// Get the active device
int device = af::getDevice();
```

Sources: [src/api/c/device.cpp:220-252]()

### Backend and Device Association

Each `af::array` is associated with a specific backend and device:

```cpp
// Get the backend of an array
af::Backend backend = af::getBackendId(array);

// Get the device of an array
int device = af::getDeviceId(array);
```

This association ensures operations are performed on the correct device and backend.

Sources: [src/api/c/device.cpp:81-105]()

### Device Properties

Device properties can be queried:

```cpp
// Print device information
af::info();

// Check if double precision is supported on device 0
bool hasDouble = af::isDoubleAvailable(0);

// Check if half precision is supported on device 0
bool hasHalf = af::isHalfAvailable(0);

// Get device information programmatically
char name[100], platform[100], toolkit[100], compute[100];
af::deviceInfo(name, platform, toolkit, compute);
```

Sources: [src/api/c/device.cpp:160-209]()

### Device Synchronization

Operations across devices can be synchronized:

```cpp
// Synchronize device 0
af::sync(0);

// Synchronize the active device
af::sync();
```

Sources: [src/api/c/device.cpp:254-261]()

## Memory Management

Each backend in ArrayFire has its own memory management system optimized for the specific hardware platform. The memory management system is critical for efficient array operations.

### Memory Management System Diagram

```mermaid
graph TD
    subgraph "Memory API"
        Alloc["af::allocV2/af_alloc_device_v2"]
        Free["af::freeV2/af_free_device_v2"]
        PinnedAlloc["af::pinned/af_alloc_pinned"]
        PinnedFree["af::freePinned/af_free_pinned"]
        Lock["af::lockArray/af_lock_array"]
        Unlock["af::unlockArray/af_unlock_array"]
    end
    
    subgraph "Unified Backend"
        Alloc --> |"Dynamic Dispatch"| BackendMgr["Backend Manager"]
        Free --> |"Dynamic Dispatch"| BackendMgr
        PinnedAlloc --> |"Dynamic Dispatch"| BackendMgr
        PinnedFree --> |"Dynamic Dispatch"| BackendMgr
        Lock --> |"Dynamic Dispatch"| BackendMgr
        Unlock --> |"Dynamic Dispatch"| BackendMgr
    end
    
    BackendMgr --> CPUMemImpl["CPU Memory Implementation"]
    BackendMgr --> CUDAMemImpl["CUDA Memory Implementation"]
    BackendMgr --> OpenCLMemImpl["OpenCL Memory Implementation"]
    BackendMgr --> OneAPIMemImpl["OneAPI Memory Implementation"]
    
    subgraph "Backend-Specific Memory"
        CPUMemImpl --> CPUAlloc["memAlloc"]
        CPUMemImpl --> CPUFree["memFree"]
        CPUMemImpl --> CPUMemLock["memLock"]
        CPUMemImpl --> CPUMemUnlock["memUnlock"]
        
        CUDAMemImpl --> CUDAAlloc["memAlloc"]
        CUDAMemImpl --> CUDAFree["memFree"]
        CUDAMemImpl --> CUDAMemLock["memLock"]
        CUDAMemImpl --> CUDAMemUnlock["memUnlock"]
        
        OpenCLMemImpl --> OpenCLAlloc["memAlloc"]
        OpenCLMemImpl --> OpenCLFree["memFree"]
        OpenCLMemImpl --> OpenCLMemLock["memLock"]
        OpenCLMemImpl --> OpenCLMemUnlock["memUnlock"]
    end
    
    subgraph "Native Memory Operations"
        CPUAlloc --> CPUMalloc["malloc"]
        CPUFree --> CPUMallocFree["free"]
        
        CUDAAlloc --> CUDAMalloc["cudaMalloc"]
        CUDAFree --> CUDAMallocFree["cudaFree"]
        
        OpenCLAlloc --> OpenCLMalloc["clCreateBuffer"]
        OpenCLFree --> OpenCLMallocFree["clReleaseMemObject"]
    end
```

Sources: [src/backend/cuda/memory.cpp](), [src/backend/opencl/memory.cpp](), [src/backend/cpu/memory.cpp]()

### Memory Allocator Interface

Each backend implements memory allocators through the `AllocatorInterface` class:

```cpp
class Allocator final : public common::AllocatorInterface {
public:
    Allocator();
    ~Allocator() = default;
    void shutdown() override;
    int getActiveDeviceId() override;
    size_t getMaxMemorySize(int id) override;
    void *nativeAlloc(const size_t bytes) override;
    void nativeFree(void *ptr) override;
};
```

This ensures consistent memory management behavior across different backends.

Sources: [src/backend/cuda/memory.hpp:60-69](), [src/backend/opencl/memory.hpp:64-73](), [src/backend/cpu/memory.hpp:55-64]()

### Memory Allocation and Deallocation

Memory allocation and deallocation functions are implemented for each backend:

```cpp
// Allocate device memory
void* ptr = af::allocV2(1024);

// Free device memory
af::freeV2(ptr);
```

Each backend implements these functions differently:
- CPU backend uses `malloc`/`free` [src/backend/cpu/memory.cpp:146-159]()
- CUDA backend uses `cudaMalloc`/`cudaFree` [src/backend/cuda/memory.cpp:153-164]()
- OpenCL backend uses `clCreateBuffer`/`clReleaseMemObject` [src/backend/opencl/memory.cpp:205-228]()

Sources: [include/af/device.h:114-181]()

### Pinned Memory

Pinned memory is especially useful for efficient host-device data transfer:

```cpp
// Allocate pinned memory
void* ptr = af::pinned(1024, f32);

// Free pinned memory
af::freePinned(ptr);
```

Pinned memory implementations vary by backend:
- CPU backend uses regular memory [src/backend/cpu/memory.cpp:87-96]()
- CUDA backend uses `cudaMallocHost`/`cudaFreeHost` [src/backend/cuda/memory.cpp:99-107]()
- OpenCL backend uses memory mapping with `CL_MEM_ALLOC_HOST_PTR` [src/backend/opencl/memory.cpp:139-184]()

Sources: [include/af/device.h:183-204]()

### Memory Locking and Unlocking

Memory locking prevents the memory manager from freeing memory that's still in use:

```cpp
// Lock array memory
af::lockArray(array);

// Check if an array is locked
bool isLocked = af::isLockedArray(array);

// Unlock array memory
af::unlockArray(array);
```

Sources: [src/api/c/memory.cpp:150-249]()

### Memory Pressure Management

ArrayFire monitors memory pressure and adjusts its behavior accordingly:

```cpp
// Get memory pressure
float pressure = getMemoryPressure();

// Set memory step size
setMemStepSize(1024 * 1024);  // 1 MB

// Get memory step size
size_t stepSize = getMemStepSize();
```

Memory information can be queried and printed:

```cpp
// Get memory information
size_t alloc_bytes, alloc_buffers, lock_bytes, lock_buffers;
af::deviceMemInfo(&alloc_bytes, &alloc_buffers, &lock_bytes, &lock_buffers);

// Print memory information
af::printMemInfo("Memory Info");
```

Sources: [src/backend/cuda/memory.cpp:38-52](), [src/backend/opencl/memory.cpp:32-46](), [src/backend/cpu/memory.cpp:33-47]()

## Backend Abstraction

ArrayFire abstracts backend-specific implementations behind a common interface to ensure consistent behavior across backends.

### Backend Interface

Each backend implements a common set of functions for:
- Device management (enumerating, selecting, querying devices)
- Memory management (allocating, freeing, locking, unlocking memory)
- Array operations (creating, manipulating arrays)

This interface allows the rest of ArrayFire to work seamlessly with any backend.

### Backend Implementation Structure

Backend-specific implementations are organized in separate directories:
- `src/backend/cpu` for the CPU backend
- `src/backend/cuda` for the CUDA backend
- `src/backend/opencl` for the OpenCL backend
- `src/backend/oneapi` for the OneAPI backend

These are compiled into separate libraries:
- `libafcpu` for the CPU backend
- `libafcuda` for the CUDA backend
- `libafopencl` for the OpenCL backend
- `libafoneapi` for the OneAPI backend

The unified backend dynamically loads these libraries at runtime through the `AFSymbolManager` class.

Sources: [src/api/unified/device.cpp:14-29]()

## Initialization and Shutdown

ArrayFire initializes backends when the first ArrayFire function is called or explicitly through `af_init()`. During initialization, it:

1. Loads available backend libraries
2. Detects available devices for each backend
3. Sets up memory management systems

On shutdown, each backend's resources are properly released:
- Memory manager shutdown [src/backend/cuda/memory.cpp:137-147]()
- Device resources cleanup
- Backend library unloading

Sources: [src/api/c/device.cpp:112-158]()

## Conclusion

The Backend System in ArrayFire provides a powerful abstraction layer that enables code to run seamlessly across different hardware platforms. By handling backend selection, device management, and memory operations in a consistent way, it allows users to write code once and run it efficiently on CPUs, GPUs, and other accelerators.

This system forms the foundation for the higher-level array operations and algorithms provided by ArrayFire, ensuring they work consistently across all supported hardware platforms.

---

# Page: Array System

# Array System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CITATION.md](.github/CITATION.md)
- [docs/details/image.dox](docs/details/image.dox)
- [examples/image_processing/confidence_connected_components.cpp](examples/image_processing/confidence_connected_components.cpp)
- [include/af/array.h](include/af/array.h)
- [include/af/defines.h](include/af/defines.h)
- [include/af/image.h](include/af/image.h)
- [include/af/index.h](include/af/index.h)
- [include/af/traits.hpp](include/af/traits.hpp)
- [include/arrayfire.h](include/arrayfire.h)
- [src/api/c/assign.cpp](src/api/c/assign.cpp)
- [src/api/c/index.cpp](src/api/c/index.cpp)
- [src/api/cpp/array.cpp](src/api/cpp/array.cpp)
- [src/api/cpp/index.cpp](src/api/cpp/index.cpp)
- [src/backend/cpu/lookup.cpp](src/backend/cpu/lookup.cpp)
- [src/backend/cpu/lookup.hpp](src/backend/cpu/lookup.hpp)
- [src/backend/cuda/lookup.hpp](src/backend/cuda/lookup.hpp)
- [src/backend/opencl/lookup.cpp](src/backend/opencl/lookup.cpp)
- [src/backend/opencl/lookup.hpp](src/backend/opencl/lookup.hpp)
- [test/array.cpp](test/array.cpp)
- [test/assign.cpp](test/assign.cpp)
- [test/index.cpp](test/index.cpp)
- [test/memory.cpp](test/memory.cpp)
- [test/regions.cpp](test/regions.cpp)

</details>



The Array System is the core data structure in ArrayFire. It provides a unified, multi-dimensional array abstraction that operates across different computational backends (CPU, CUDA, OpenCL, and OneAPI). This page explains the array architecture, creation methods, memory management, and operations.

For information about JIT compilation of array operations, see [JIT Compilation](#2.3). For detailed memory management, see [Memory Management](#2.4).

## Array Structure

The `af::array` class is the primary user-facing object, representing a multi-dimensional tensor in ArrayFire. It serves as a high-level wrapper around the C-style `af_array` type, which is essentially an opaque handle to backend-specific array implementations.

```mermaid
classDiagram
    class "af::array" {
        -af_array arr
        +array()
        +array(const af_array handle)
        +array(dim_t dim0, dtype ty)
        +array(dim_t dim0, dim_t dim1, dtype ty)
        +array(dim_t dim0, dim_t dim1, dim_t dim2, dtype ty)
        +array(dim_t dim0, dim_t dim1, dim_t dim2, dim_t dim3, dtype ty)
        +array(const dim4& dims, dtype ty)
        +~array()
        +eval()
        +get() : af_array
        +elements() : dim_t
        +host(void *ptr) const
        +type() : af::dtype
        +dims() : dim4
        +numdims() : unsigned
        +bytes() : size_t
        +operator()(const index&) : array_proxy
    }
    
    class "af_array" {
        <<C Handle>>
    }
    
    class "array_proxy" {
        -array_proxy_impl* impl
        +operator array()
    }
    
    class "array_proxy_impl" {
        -array* parent_
        -af_index_t indices_[4]
        -bool is_linear_
        -bool delete_on_destruction_
    }
    
    "af::array" --> "af_array" : wraps
    "af::array" --> "array_proxy" : returns for indexing
    "array_proxy" --> "array_proxy_impl" : contains
    "array_proxy_impl" --> "af::array" : references parent
```

Sources: [include/af/array.h:37-185](). [src/api/cpp/array.cpp:144-173]().

Every `af::array` instance contains:

1. An `af_array` handle that points to the actual data in device memory
2. Methods to query array properties (dimensions, type, etc.)
3. Operators for mathematical and indexing operations

### Key Properties

Arrays in ArrayFire have the following characteristics:

- **Dimensions**: Up to 4 dimensions (defined by `AF_MAX_DIMS`)
- **Data Types**: Support for various types (float, double, complex, integers, etc.)
- **Memory Layout**: Column-major ordering (like Fortran, MATLAB, R)
- **Backend Agnostic**: Same API across CPU, CUDA, OpenCL, and OneAPI backends

```mermaid
graph TD
    subgraph "Array Characteristics"
        A["af::array"] --- B["Multiple Dimensions<br/>(up to 4)"]
        A --- C["Various Data Types<br/>(f32, f64, c32, c64, int, etc.)"]
        A --- D["Column-Major<br/>Storage"]
        A --- E["Backend Agnostic"]
    end
    
    subgraph "Array Capabilities"
        A --- AA["Querying Properties<br/>(dimensions, type, etc.)"]
        A --- BB["Mathematical Operations<br/>(+, -, *, /, etc.)"]
        A --- CC["Indexing and Slicing"]
        A --- DD["Memory Management<br/>(reference counting)"]
    end
```

Sources: [include/af/array.h:186-224](). [include/af/defines.h:70-232]().

## Array Creation

ArrayFire provides multiple ways to create arrays:

| Constructor Type | Example | Description |
|-----------------|---------|-------------|
| Default | `array a;` | Empty array |
| Empty with dims | `array a(5, 5, f32);` | 5×5 array of floats with undefined content |
| With data | `array a(5, 5, data_ptr);` | 5×5 array initialized with data from pointer |
| Copy | `array b(a);` | Array copy (shallow) |
| From dimension | `array a(dim4(5,5,3,2), f32);` | Multi-dimensional array |
| From other array | `array b = a(seq(0,4), 0);` | Create from subset of existing array |

### Constructors

The `af::array` class provides numerous constructors for different initialization scenarios:

```mermaid
graph TD
    A["array()"] -->|"Empty array"| Result
    B["array(dim_t dim0, dtype ty)"] -->|"1D array"| Result
    C["array(dim_t dim0, dim_t dim1, dtype ty)"] -->|"2D array"| Result
    D["array(dim_t dim0, dim_t dim1, dim_t dim2, dtype ty)"] -->|"3D array"| Result
    E["array(dim_t dim0, dim_t dim1, dim_t dim2, dim_t dim3, dtype ty)"] -->|"4D array"| Result
    F["array(const dim4& dims, dtype ty)"] -->|"N-D array"| Result
    G["array(dim_t dim0, const T* ptr, source src)"] -->|"1D array from data"| Result
    H["array(const array& other)"] -->|"Copy constructor"| Result
    I["array(array&& other)"] -->|"Move constructor"| Result
    
    Result["af::array instance"]
```

Sources: [src/api/cpp/array.cpp:176-247](). [include/af/array.h:186-341]().

## Type System

ArrayFire's `af::array` supports multiple data types, defined by the `af::dtype` enumeration:

| Type | Description | C++ Type |
|------|-------------|---------|
| f32 | 32-bit float | float |
| c32 | 32-bit complex | af::cfloat |
| f64 | 64-bit float | double |
| c64 | 64-bit complex | af::cdouble |
| b8 | 8-bit boolean | char |
| s32 | 32-bit signed int | int |
| u32 | 32-bit unsigned int | unsigned |
| u8 | 8-bit unsigned int | unsigned char |
| s64 | 64-bit signed int | long long |
| u64 | 64-bit unsigned int | unsigned long long |
| s16 | 16-bit signed int | short |
| u16 | 16-bit unsigned int | unsigned short |
| f16 | 16-bit float | half |
| s8 | 8-bit signed int | signed char |

The type system uses template specialization through `dtype_traits` to map C++ types to ArrayFire types.

Sources: [include/af/defines.h:210-232](). [include/af/traits.hpp:20-180]().

## Indexing and Slicing

ArrayFire provides a powerful indexing system that allows accessing elements, rows, columns, and arbitrary slices of arrays.

### Indexing Mechanisms

```mermaid
graph TD
    A["af::array a(5, 5)"] --> B["Single Element<br/>a(2, 3)"]
    A --> C["Row<br/>a(2, span)"]
    A --> D["Column<br/>a(span, 3)"]
    A --> E["Range<br/>a(seq(1, 3), seq(2, 4))"]
    A --> F["Array-based<br/>a(index(indices))"]
    
    subgraph "Index Types"
        G["Integer<br/>(single element)"]
        H["span<br/>(entire dimension)"]
        I["seq<br/>(range of elements)"]
        J["af::array<br/>(array of indices)"]
    end
```

Sources: [include/af/index.h:41-166](). [src/api/cpp/array.cpp:384-427]().

### Array Proxy System

When indexing an array, ArrayFire returns an `array_proxy` object, which represents a reference to a subset of the original array:

```mermaid
sequenceDiagram
    participant User
    participant array as af::array
    participant proxy as array_proxy
    participant impl as array_proxy_impl
    
    User->>array: a(seq(1,3), 2)
    array->>proxy: Create array_proxy
    proxy->>impl: Create with parent & indices
    
    User->>proxy: Assign value
    proxy->>array: Modify original data
    
    User->>proxy: Convert to array
    proxy->>array: Create new array with subset data
```

The proxy system allows both reading and writing to array slices with convenient syntax:

```
array a = randu(5, 5);   // Create random array
a(seq(1, 3), 2) = 0;     // Set values to zero
array b = a(0, span);    // Extract first row
```

Sources: [src/api/cpp/array.cpp:144-173](). [src/api/cpp/array.cpp:596-763]().

## Memory Management

ArrayFire uses reference counting to manage array memory. This allows multiple `af::array` objects to share the same underlying data without unnecessary copies.

```mermaid
graph TD
    subgraph "Host Code"
        A["array a = randu(5, 5)"] --> B["array b = a"]
        B --> C["b(0, 0) = 42"] --> D["// a and b now different"]
    end
    
    subgraph "Internal Memory"
        AA["Memory Block X"] --> BB["Referenced by 'a'"]
        AA --> CC["Copied as Memory Block Y<br>due to modification"]
        CC --> DD["Referenced by 'b'"]
    end
```

### Key Memory Features

1. **Reference Counting**: Multiple arrays can point to the same memory
2. **Copy-on-Write**: When modifying a shared array, a copy is made automatically
3. **Automatic Cleanup**: Memory is freed when no arrays reference it
4. **Explicit Control**: `copy()`, `eval()` to manage copies and execution

Sources: [src/api/cpp/array.cpp:254-313](). [test/memory.cpp:42-67]().

## Array Operations

ArrayFire arrays support a comprehensive set of operations:

### Mathematical Operations

Arrays support standard mathematical operations through operator overloading:

```
array a = randu(5, 5);
array b = randu(5, 5);
array c = a + b;         // Addition
array d = a * b;         // Element-wise multiplication
array e = sin(a);        // Apply sine function
```

Sources: [src/api/cpp/array.cpp:797-896](). [src/api/cpp/array.cpp:929-969]().

### Assignment Operations

Arrays can be assigned values and modified:

```
array a = randu(5, 5);
a += 1;                  // Add 1 to all elements
a(0, span) = 0;          // Set first row to zero
```

Sources: [src/api/cpp/array.cpp:683-716](). [src/api/cpp/array.cpp:797-843]().

## Backend Integration

The `af::array` class provides a uniform interface across different computational backends:

```mermaid
graph TD
    AF["af::array"] --> Handle["af_array Handle"]
    
    Handle --> Backend["Backend Manager"]
    
    Backend --> CPU["CPU Backend<br>(libafcpu)"]
    Backend --> CUDA["CUDA Backend<br>(libafcuda)"]
    Backend --> OpenCL["OpenCL Backend<br>(libafopencl)"]
    Backend --> OneAPI["OneAPI Backend<br>(libafoneapi)"]
    
    CPU --> CPUImpl["CPU Array Implementation"]
    CUDA --> CUDAImpl["CUDA Array Implementation"]
    OpenCL --> OCLImpl["OpenCL Array Implementation"]
    OneAPI --> OneAPIImpl["OneAPI Array Implementation"]
```

When operations are performed on arrays, they are dispatched to the appropriate backend based on the active backend setting.

Sources: [src/api/cpp/array.cpp:254-313](). [include/arrayfire.h:372-404]().

## Real-world Usage Examples

### Basic Array Creation and Manipulation

```cpp
// Create a 5x5 array of random values
array a = randu(5, 5);

// Set the first row to zero
a(0, span) = 0;

// Extract the second column
array col = a(span, 1);

// Create a complex array
array c = constant(cfloat(1, 2), 3, 3);
```

### Advanced Indexing

```cpp
// Create array of indices
array indices = range(dim4(3, 3));

// Use array as indices
array values = array(5, 5);
array extracted = values(indices);

// Lookup values
array result = lookup(values, indices, 0);
```

Sources: [test/index.cpp:1-156](). [test/array.cpp:1-122](). [test/assign.cpp:1-151]().

## Summary

The ArrayFire Array System provides a powerful, flexible, and efficient representation of multi-dimensional arrays. It combines:

1. A simple, user-friendly interface
2. Efficient memory management through reference counting
3. Powerful indexing and slicing capabilities
4. Support for a wide range of data types
5. Unified operations across different computational backends

This system enables users to express complex numerical computations in a concise and readable manner while leveraging the computational power of CPUs and accelerators like GPUs.

Sources: [include/af/array.h:1-69](). [include/arrayfire.h:1-40]().

---

# Page: JIT Compilation

# JIT Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md)
- [README.md](README.md)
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
- [examples/unified/basic.cpp](examples/unified/basic.cpp)
- [src/backend/common/jit/BufferNodeBase.hpp](src/backend/common/jit/BufferNodeBase.hpp)
- [src/backend/common/jit/NaryNode.hpp](src/backend/common/jit/NaryNode.hpp)
- [src/backend/common/jit/Node.cpp](src/backend/common/jit/Node.cpp)
- [src/backend/common/jit/Node.hpp](src/backend/common/jit/Node.hpp)
- [src/backend/common/jit/ScalarNode.hpp](src/backend/common/jit/ScalarNode.hpp)
- [src/backend/common/jit/ShiftNodeBase.hpp](src/backend/common/jit/ShiftNodeBase.hpp)
- [src/backend/cpu/jit/BinaryNode.hpp](src/backend/cpu/jit/BinaryNode.hpp)
- [src/backend/cpu/jit/BufferNode.hpp](src/backend/cpu/jit/BufferNode.hpp)
- [src/backend/cpu/jit/Node.hpp](src/backend/cpu/jit/Node.hpp)
- [src/backend/cpu/jit/ScalarNode.hpp](src/backend/cpu/jit/ScalarNode.hpp)
- [src/backend/cpu/jit/UnaryNode.hpp](src/backend/cpu/jit/UnaryNode.hpp)
- [src/backend/cuda/jit.cpp](src/backend/cuda/jit.cpp)
- [src/backend/opencl/jit.cpp](src/backend/opencl/jit.cpp)

</details>



ArrayFire's Just-In-Time (JIT) compilation system is a core optimization component that fuses multiple array operations into a single kernel. This significantly improves performance by reducing kernel launches, improving memory access patterns, and eliminating temporary allocations. This document explains how the JIT system works internally in ArrayFire. For general usage guidance on writing efficient ArrayFire code, see [Timing ArrayFire Code](#timing).

## Overview

ArrayFire's JIT engine automatically aggregates compatible array operations by constructing an Abstract Syntax Tree (AST) that represents a sequence of operations. When execution is necessary, the AST is compiled into a single, optimized kernel that is executed on the target hardware (CPU, CUDA, OpenCL, or oneAPI).

```mermaid
graph TD
    subgraph "JIT Compilation Flow"
        Op1["Array Operation 1"] --> AST["Abstract Syntax Tree"]
        Op2["Array Operation 2"] --> AST
        Op3["Array Operation 3"] --> AST
        
        AST --> Analysis["Tree Analysis"]
        Analysis --> Decision{"Compile Now?"}
        Decision -->|"Yes"| CodeGen["Code Generation"]
        Decision -->|"No"| Store["Store Tree for Later"]
        Store -->|"Later eval()"| CodeGen
        
        CodeGen --> Execute["Execute Kernel"]
        Execute --> Result["Result Array"]
        
        Cache["Kernel Cache"] -.->|"Lookup"| CodeGen
        Execute -.->|"Store"| Cache
    end
```

Sources:
- [docs/pages/jit.md]()
- [src/backend/cuda/jit.cpp]()
- [src/backend/opencl/jit.cpp]()

## JIT Node System

The JIT system represents operations as nodes in an AST. Each node encapsulates one operation and has references to its input nodes.

### Node Class Hierarchy

```mermaid
classDiagram
    class Node {
        +af::dtype m_type
        +int m_height
        +kNodeType m_node_type
        +array~Node_ptr~ m_children
        +getNodesMap()
        +genKerName()
        +genParams()
        +genOffsets()
        +genFuncs()
        +setArgs()
    }
    
    class BufferNode {
        +ParamType m_param
        +DataType m_data
        +unsigned m_bytes
        +bool m_linear_buffer
    }
    
    class ScalarNode {
        +T m_val
    }
    
    class NaryNode {
        +int m_num_children
        +const char* m_op_str
        +af_op_t m_op
    }
    
    class ShiftNode {
        +BufferNode m_buffer_node
        +array~int,4~ m_shifts
    }
    
    class BinaryNode {
        +af_op_t op
    }
    
    class UnaryNode {
        +af_op_t op
    }
    
    Node <|-- BufferNode
    Node <|-- ScalarNode
    Node <|-- NaryNode
    Node <|-- ShiftNode
    NaryNode <|-- BinaryNode
    NaryNode <|-- UnaryNode
```

Sources:
- [src/backend/common/jit/Node.hpp]()
- [src/backend/common/jit/BufferNodeBase.hpp]()
- [src/backend/common/jit/ScalarNode.hpp]()
- [src/backend/common/jit/NaryNode.hpp]()
- [src/backend/common/jit/ShiftNodeBase.hpp]()
- [src/backend/cpu/jit/BinaryNode.hpp]()
- [src/backend/cpu/jit/UnaryNode.hpp]()

### Node Types

| Node Type | Description | Purpose |
|-----------|-------------|---------|
| BufferNode | Represents array data | Holds pointers to actual array data in device memory |
| ScalarNode | Represents scalar constants | Stores immediate values for calculations |
| NaryNode | Base for operation nodes | Handles operations with multiple inputs |
| BinaryNode | Binary operations | Handles operations like addition, multiplication, etc. |
| UnaryNode | Unary operations | Handles operations like sin, abs, etc. |
| ShiftNode | Array index shifting | Manages offsets in array access patterns |

Sources:
- [src/backend/common/jit/Node.hpp]()
- [src/backend/common/jit/BufferNodeBase.hpp:22-123]()
- [src/backend/common/jit/ScalarNode.hpp:22-94]()
- [src/backend/common/jit/NaryNode.hpp:27-101]()
- [src/backend/common/jit/ShiftNodeBase.hpp:26-128]()

## JIT Evaluation Process

The JIT evaluation process consists of several stages:

1. **AST Building**: Each operation adds a node to the AST
2. **Evaluation Triggering**: Evaluation occurs when:
   - `eval()` is explicitly called
   - A non-JIT operation requires the result
   - The AST reaches a certain height (complexity)
   - Memory pressure requires evaluation
3. **Code Generation**: The AST is traversed to generate kernel code
4. **Kernel Compilation**: The generated code is compiled
5. **Execution**: The compiled kernel is executed

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant AF as "ArrayFire API"
    participant AST as "JIT AST"
    participant CodeGen as "Code Generator"
    participant Cache as "Kernel Cache"
    participant Backend as "Backend (CUDA/OpenCL/CPU)"
    
    User->>AF: Array Operation
    AF->>AST: Create/Add Node
    
    Note over AST: Accumulate Operations

    alt Explicit Eval
        User->>AF: eval()
        AF->>AST: Request Evaluation
    else Implicit Eval (Tree Height/Memory)
        AST->>AST: Check Heuristics
    else Non-JIT Operation
        User->>AF: Non-JIT Operation
        AF->>AST: Request Evaluation
    end
    
    AST->>CodeGen: Generate Kernel Code
    CodeGen->>Cache: Check Cache
    
    alt Cache Hit
        Cache->>Backend: Get Cached Kernel
    else Cache Miss
        CodeGen->>Backend: Compile Kernel
        Backend->>Cache: Store Kernel
    end
    
    Backend->>Backend: Execute Kernel
    Backend->>AF: Return Result
    AF->>User: Return Array
```

Sources:
- [src/backend/cuda/jit.cpp:348-546]()
- [src/backend/opencl/jit.cpp:309-490]()

## Code Generation Process

Code generation is a key part of the JIT system. The process:

1. Builds a tree of nodes representing operations
2. Determines function parameters and buffer references
3. Generates kernel code by traversing the node tree
4. Handles offsets and indexing for each operation
5. Creates specialized kernels for different backends

The kernel code includes:
- Type definitions
- Parameter declarations
- Loop structures (linear or strided)
- Offset calculations
- Operation code

Sources:
- [src/backend/cuda/jit.cpp:67-318]()
- [src/backend/opencl/jit.cpp:65-270]()

## JIT Performance Benefits

The JIT system provides several performance benefits:

1. **Kernel Fusion**: Multiple operations are combined into a single kernel, reducing launch overhead
2. **Cache Utilization**: Better cache usage as intermediate results remain in cache
3. **Memory Bandwidth Optimization**: Reduced memory traffic by avoiding intermediate writes/reads
4. **Computation Elimination**: Operations that don't affect the final result can be eliminated

This is especially important for GPU computing where kernel launch overhead and memory bandwidth can be significant bottlenecks.

Sources:
- [docs/pages/jit.md:23-37]()
- [docs/pages/getting_started.md:116-125]()

## JIT Configuration and Tuning

ArrayFire provides environment variables to configure and debug the JIT system:

| Environment Variable | Description | Default Value |
|---------------------|-------------|---------------|
| AF_CUDA_MAX_JIT_LEN | Maximum height of CUDA JIT tree before forcing evaluation | 100 |
| AF_OPENCL_MAX_JIT_LEN | Maximum height of OpenCL JIT tree before forcing evaluation | 100 (50 on OSX) |
| AF_CPU_MAX_JIT_LEN | Maximum height of CPU JIT tree before forcing evaluation | 100 |
| AF_JIT_KERNEL_TRACE | Path for storing JIT kernel source code | Not set |
| AF_JIT_KERNEL_CACHE_DIRECTORY | Path for storing compiled JIT kernels | Platform specific |

Sources:
- [docs/pages/configuring_arrayfire_environment.md:207-276]()

## Backend-specific JIT Implementations

Each backend has its own JIT implementation to handle target-specific code generation and compilation:

### CUDA Backend

- Uses NVRTC for runtime compilation
- Supports various compute capabilities
- Stores kernels in a cache for reuse
- Handles linearization optimizations

Sources:
- [src/backend/cuda/jit.cpp]()

### OpenCL Backend

- Generates OpenCL C code
- Handles device-specific optimizations
- Uses runtime compilation for kernel generation
- Supports both GPU and CPU targets through OpenCL

Sources:
- [src/backend/opencl/jit.cpp]()

### CPU Backend

- Uses templated C++ functions
- Vectorizes operations for SIMD hardware
- Optimizes memory access patterns
- Handles thread-level parallelism

Sources:
- [src/backend/cpu/jit/Node.hpp]()

## JIT Heuristics for Evaluation

The JIT system uses several heuristics to decide when to evaluate nodes:

```mermaid
flowchart TD
    Start["New Operation"] --> Check["Check Heuristics"]
    Check --> H1{"Tree Height\n> Threshold?"}
    H1 -->|"Yes"| Evaluate["Evaluate AST"]
    H1 -->|"No"| H2{"Parameter Size\n> Threshold?"}
    H2 -->|"Yes"| Evaluate
    H2 -->|"No"| H3{"Memory Pressure\n> Threshold?"}
    H3 -->|"Yes"| Evaluate
    H3 -->|"No"| Store["Store in AST"]
    
    Store --> NextOp["Next Operation"]
    NextOp --> Check
```

Sources:
- [src/backend/common/jit/Node.hpp:27-32]()
- [src/backend/common/jit/NaryNode.hpp:116-138]()

## Example JIT Optimization

To demonstrate JIT optimization, consider this example from the documentation:

Without JIT optimization (forced evaluation at each step):
```cpp
temp = x * x;
temp.eval();
temp += y * y;
temp.eval();
temp = sqrt(temp);
temp.eval();
temp = temp < 1;
temp.eval();
```

With JIT optimization (single kernel):
```cpp
temp = sqrt(x*x + y*y) < 1;
temp.eval();
```

The JIT version can be 2-2.7× faster, especially for large arrays where computational load dominates.

Sources:
- [docs/pages/jit.md:39-98]()

## Debugging JIT Kernels

For debugging JIT-generated kernels:

1. Use `AF_JIT_KERNEL_TRACE` to dump generated kernel code
2. Use `AF_TRACE=jit` to log JIT compilation activities
3. Use `AF_PRINT_ERRORS=1` for more detailed error messages

Sources:
- [docs/pages/debugging.md:7-11]()
- [docs/pages/configuring_arrayfire_environment.md:243-267]()

## Best Practices

To get the best performance from ArrayFire's JIT system:

1. **Minimize explicit evaluations**: Let ArrayFire decide when to evaluate operations
2. **Chain operations**: Combine multiple operations into a single expression
3. **Avoid unnecessary temporary variables**: Reuse arrays when possible
4. **Be aware of evaluation triggers**: Non-JIT operations force evaluation
5. **For accurate timing**: Use `eval()` and `sync()` functions to ensure operations complete

Sources:
- [docs/pages/jit.md]()
- [docs/pages/timing.md:9-21]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/details/backend.dox](docs/details/backend.dox)
- [include/af/backend.h](include/af/backend.h)
- [include/af/device.h](include/af/device.h)
- [src/api/c/device.cpp](src/api/c/device.cpp)
- [src/api/c/memory.cpp](src/api/c/memory.cpp)
- [src/api/cpp/device.cpp](src/api/cpp/device.cpp)
- [src/api/unified/device.cpp](src/api/unified/device.cpp)
- [src/backend/cpu/memory.cpp](src/backend/cpu/memory.cpp)
- [src/backend/cpu/memory.hpp](src/backend/cpu/memory.hpp)
- [src/backend/cuda/memory.cpp](src/backend/cuda/memory.cpp)
- [src/backend/cuda/memory.hpp](src/backend/cuda/memory.hpp)
- [src/backend/opencl/memory.cpp](src/backend/opencl/memory.cpp)
- [src/backend/opencl/memory.hpp](src/backend/opencl/memory.hpp)

</details>



ArrayFire's memory management system handles efficient allocation, tracking, and deallocation of memory across different backends (CPU, CUDA, OpenCL, OneAPI). This document explains the memory management architecture, APIs, and how ArrayFire optimizes memory usage for high-performance operations. For information about array operations that use this memory, see [Array System](#2.2).

## Overview

ArrayFire implements a custom memory management system that minimizes expensive device memory allocations and deallocations by recycling memory buffers. Each backend (CPU, CUDA, OpenCL, OneAPI) has its own implementation of the memory manager interface tailored to the specific platform requirements.

```mermaid
flowchart TD
    subgraph "Memory Management System"
        direction LR
        AppCode["Application Code"] --> |"Uses"| MemoryAPI["Memory Management API"]
        MemoryAPI --> |"Routes to"| MemManager["Memory Manager"]
        MemManager --> |"Delegates to"| BackendManager["Backend-Specific Manager"]
        
        BackendManager --> CPUAlloc["CPU Allocator"]
        BackendManager --> CUDAAlloc["CUDA Allocator"]
        BackendManager --> OpenCLAlloc["OpenCL Allocator"]
        BackendManager --> OneAPIAlloc["OneAPI Allocator"]
        
        CPUAlloc --> |"malloc/free"| HostMem["Host Memory"]
        CUDAAlloc --> |"cudaMalloc/cudaFree"| DeviceMem["CUDA Device Memory"]
        OpenCLAlloc --> |"clCreateBuffer/clReleaseMemObject"| CLMem["OpenCL Device Memory"]
        OneAPIAlloc --> |"SYCL allocation"| SYCLMem["SYCL Device Memory"]
        
        subgraph "Secondary Systems"
            PinnedManager["Pinned Memory Manager"] 
            GC["Garbage Collection"]
            MemInfo["Memory Info Tracking"]
        end
        
        MemManager --> PinnedManager
        MemManager --> GC
        MemManager --> MemInfo
    end
```

Sources:
[src/backend/cuda/memory.cpp:35-97](src/backend/cuda/memory.cpp:35-97)
[src/backend/opencl/memory.cpp:30-52](src/backend/opencl/memory.cpp:30-52)
[src/backend/cpu/memory.cpp:31-54](src/backend/cpu/memory.cpp:31-54)

## Memory Management Architecture

ArrayFire's memory management is built on the `AllocatorInterface` class, with backend-specific implementations that handle native memory operations.

```mermaid
classDiagram
    class AllocatorInterface {
        <<interface>>
        +shutdown()
        +getActiveDeviceId() int
        +getMaxMemorySize(id) size_t
        +nativeAlloc(bytes) void*
        +nativeFree(ptr) void
    }
    
    class Allocator {
        +Allocator()
        +shutdown()
        +getActiveDeviceId() int
        +getMaxMemorySize(id) size_t
        +nativeAlloc(bytes) void*
        +nativeFree(ptr) void
    }
    
    class AllocatorPinned {
        +AllocatorPinned()
        +shutdown()
        +getActiveDeviceId() int
        +getMaxMemorySize(id) size_t
        +nativeAlloc(bytes) void*
        +nativeFree(ptr) void
    }
    
    AllocatorInterface <|-- Allocator
    AllocatorInterface <|-- AllocatorPinned
    
    class MemoryManagerBase {
        +alloc(userLock, dims, bytes) void*
        +unlock(ptr, userUnlock) void
        +userLock(ptr) void
        +userUnlock(ptr) void
        +isUserLocked(ptr) bool
        +getMemoryPressure() float
        +signalMemoryCleanup() void
    }
    
    Allocator --> MemoryManagerBase : uses
    AllocatorPinned --> MemoryManagerBase : uses
```

Sources:
[src/backend/cuda/memory.hpp:60-84](src/backend/cuda/memory.hpp:60-84)
[src/backend/opencl/memory.hpp:63-87](src/backend/opencl/memory.hpp:63-87)
[src/backend/cpu/memory.hpp:54-64](src/backend/cpu/memory.hpp:54-64)

### Backend-Specific Memory Managers

Each backend implements its own memory management system by deriving from the `AllocatorInterface` class:

1. **CPU Backend**: Uses standard `malloc` and `free` functions for memory operations.
2. **CUDA Backend**: Uses `cudaMalloc` and `cudaFree` for device memory.
3. **OpenCL Backend**: Uses `clCreateBuffer` and `clReleaseMemObject` for device memory.
4. **OneAPI Backend**: Uses SYCL memory allocation mechanisms.

Each backend implementation has two main allocator classes:
- `Allocator`: Manages device memory
- `AllocatorPinned`: Manages pinned/page-locked host memory

Sources:
[src/backend/cuda/memory.cpp:136-190](src/backend/cuda/memory.cpp:136-190)
[src/backend/opencl/memory.cpp:186-290](src/backend/opencl/memory.cpp:186-290)
[src/backend/cpu/memory.cpp:125-159](src/backend/cpu/memory.cpp:125-159)

## Memory Types

ArrayFire handles three main types of memory:

### 1. Device Memory

Device memory is allocated on the compute device (GPU for CUDA/OpenCL, or main memory for CPU backend). The device memory is managed by the primary memory manager of each backend.

Key functions for device memory:
- `memAlloc`: Allocates memory on the device
- `memFree`: Releases memory on the device
- `memLock`/`memUnlock`: Controls if memory can be recycled
- `isLocked`: Checks if memory is currently locked

Example usage (internal):
```cpp
// Allocate device memory
template<typename T>
uptr<T> memAlloc(const size_t &elements) {
    dim4 dims(elements);
    void *ptr = memoryManager().alloc(false, 1, dims.get(), sizeof(T));
    return uptr<T>(static_cast<T *>(ptr), memFree);
}

// Free device memory
void memFree(void *ptr) { 
    memoryManager().unlock(ptr, false); 
}
```

Sources:
[src/backend/cuda/memory.cpp:63-91](src/backend/cuda/memory.cpp:63-91)
[src/backend/opencl/memory.cpp:57-131](src/backend/opencl/memory.cpp:57-131)
[src/backend/cpu/memory.cpp:56-79](src/backend/cpu/memory.cpp:56-79)

### 2. Pinned Memory

Pinned memory (or page-locked memory) is host memory that cannot be paged out, allowing for faster data transfers between host and device. This is particularly important for CUDA and OpenCL backends.

Key functions for pinned memory:
- `pinnedAlloc`: Allocates pinned memory
- `pinnedFree`: Releases pinned memory

Sources:
[src/backend/cuda/memory.cpp:99-134](src/backend/cuda/memory.cpp:99-134)
[src/backend/opencl/memory.cpp:139-184](src/backend/opencl/memory.cpp:139-184)
[src/backend/cpu/memory.cpp:87-123](src/backend/cpu/memory.cpp:87-123)

### 3. Host Memory

Regular host memory can be allocated using the standard host memory functions:
- `af_alloc_host` / `af::allocHost`: Allocates host memory
- `af_free_host` / `af::freeHost`: Frees host memory

Sources:
[include/af/device.h:216-243](include/af/device.h:216-243)
[src/api/unified/device.cpp:103-111](src/api/unified/device.cpp:103-111)

## Memory Management API

ArrayFire provides both C and C++ APIs for memory management.

### C++ API

```cpp
namespace af {
    // Device memory management
    void* alloc(const size_t elements, const af::dtype type);       // Deprecated
    void* allocV2(const size_t bytes);                              // Recommended
    void free(const void* ptr);                                     // Deprecated
    void freeV2(const void* ptr);                                   // Recommended
    
    // Pinned memory management
    void* pinned(const size_t elements, const af::dtype type);
    void freePinned(const void* ptr);
    
    // Host memory management
    void* allocHost(const size_t elements, const af::dtype type);
    void freeHost(const void* ptr);
    
    // Memory info
    void deviceMemInfo(size_t* alloc_bytes, size_t* alloc_buffers,
                      size_t* lock_bytes, size_t* lock_buffers);
    void printMemInfo(const char* msg = NULL, const int device_id = -1);
    void deviceGC();
    
    // Memory step size
    void setMemStepSize(const size_t size);
    size_t getMemStepSize();
}
```

Sources:
[include/af/device.h:105-291](include/af/device.h:105-291)
[src/api/cpp/device.cpp:101-201](src/api/cpp/device.cpp:101-201)

### C API

```c
// Device memory management
af_err af_alloc_device(void** ptr, const dim_t bytes);                // Deprecated
af_err af_alloc_device_v2(void** ptr, const dim_t bytes);             // Recommended
af_err af_free_device(void* ptr);                                     // Deprecated
af_err af_free_device_v2(void* ptr);                                  // Recommended

// Pinned memory management
af_err af_alloc_pinned(void** ptr, const dim_t bytes);
af_err af_free_pinned(void* ptr);

// Host memory management
af_err af_alloc_host(void** ptr, const dim_t bytes);
af_err af_free_host(void* ptr);

// Device array creation from memory
af_err af_device_array(af_array* arr, void* data, const unsigned ndims,
                      const dim_t* const dims, const af_dtype type);

// Memory info
af_err af_device_mem_info(size_t* alloc_bytes, size_t* alloc_buffers,
                         size_t* lock_bytes, size_t* lock_buffers);
af_err af_print_mem_info(const char* msg, const int device_id);
af_err af_device_gc();

// Memory step size
af_err af_set_mem_step_size(const size_t step_bytes);
af_err af_get_mem_step_size(size_t* step_bytes);

// Array locking
af_err af_lock_array(const af_array arr);
af_err af_unlock_array(const af_array arr);
af_err af_is_locked_array(bool* res, const af_array arr);
af_err af_get_device_ptr(void** ptr, const af_array arr);
```

Sources:
[include/af/device.h:295-619](include/af/device.h:295-619)
[src/api/c/memory.cpp:54-376](src/api/c/memory.cpp:54-376)

## Memory Allocation Workflow

The following diagram illustrates how memory is allocated, managed, and freed in ArrayFire:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "ArrayFire API"
    participant MM as "Memory Manager"
    participant NAlloc as "Native Allocator"
    
    User->>API: allocV2(bytes)
    API->>MM: memAllocUser(bytes)
    MM->>MM: Check recycled buffers
    
    alt Suitable recycled buffer exists
        MM-->>API: Return recycled buffer
    else No suitable buffer
        MM->>NAlloc: nativeAlloc(bytes)
        NAlloc-->>MM: Return new buffer
        MM->>MM: Track new buffer
        MM-->>API: Return new buffer
    end
    
    API-->>User: Return buffer pointer
    
    Note over User,NAlloc: Later...
    
    User->>API: freeV2(ptr)
    API->>MM: memFreeUser(ptr)
    MM->>MM: Mark buffer as available for recycling
    
    Note over MM: Memory is not immediately freed<br>but recycled for future allocations
    
    Note over User,NAlloc: When memory pressure occurs...
    
    MM->>MM: signalMemoryCleanup()
    MM->>NAlloc: nativeFree(recycled_ptr)
    NAlloc->>NAlloc: Release memory to system
```

Sources:
[src/backend/cuda/memory.cpp:63-91](src/backend/cuda/memory.cpp:63-91)
[src/api/c/memory.cpp:251-307](src/api/c/memory.cpp:251-307)

## Memory Optimization Features

### Memory Pool and Recycling

ArrayFire uses a memory pool to recycle memory blocks, avoiding expensive allocations and deallocations. When memory is "freed" by the user, it's not immediately released back to the system but kept in a pool for future use.

### Memory Step Size

Memory allocations are rounded up to a configurable step size, which helps reduce fragmentation and increases the chances of finding suitable recycled buffers.

```cpp
// Set the memory step size
void setMemStepSize(size_t step_bytes);

// Get the current memory step size
size_t getMemStepSize();
```

Sources:
[src/backend/cuda/memory.cpp:47-51](src/backend/cuda/memory.cpp:47-51)
[src/backend/opencl/memory.cpp:41-45](src/backend/opencl/memory.cpp:41-45)
[src/backend/cpu/memory.cpp:42-46](src/backend/cpu/memory.cpp:42-46)

### Memory Pressure Management

ArrayFire manages memory pressure to determine when to actually free memory back to the system.

```cpp
// Get current memory pressure (0.0-1.0)
float getMemoryPressure();

// Get memory pressure threshold
float getMemoryPressureThreshold();

// Check if a JIT tree exceeds memory pressure
bool jitTreeExceedsMemoryPressure(size_t bytes);
```

Sources:
[src/backend/cuda/memory.cpp:38-45](src/backend/cuda/memory.cpp:38-45)
[src/backend/opencl/memory.cpp:32-39](src/backend/opencl/memory.cpp:32-39)
[src/backend/cpu/memory.cpp:33-40](src/backend/cpu/memory.cpp:33-40)

### Memory Locking

Memory can be locked to prevent the memory manager from recycling it. This is useful when the user needs direct access to device memory.

```cpp
// Lock an array's memory
af_err af_lock_array(const af_array arr);

// Unlock an array's memory
af_err af_unlock_array(const af_array arr);

// Check if an array's memory is locked
af_err af_is_locked_array(bool *res, const af_array arr);
```

Sources:
[src/api/c/memory.cpp:151-215](src/api/c/memory.cpp:151-215)

## Memory Debugging and Monitoring

ArrayFire provides functions to get information about memory usage and to diagnose memory-related issues:

### Memory Information

```cpp
// Get device memory usage information
void deviceMemInfo(size_t *alloc_bytes, size_t *alloc_buffers,
                   size_t *lock_bytes, size_t *lock_buffers);

// Print memory information
void printMemInfo(const char *msg = NULL, const int device_id = -1);
```

The output of `printMemInfo` includes:
- POINTER: The hex address of the memory pointer
- SIZE: Size of the memory allocation
- AF LOCK: Whether ArrayFire is using this memory
- USER LOCK: Whether the user has locked this memory

Sources:
[src/backend/cuda/memory.cpp:59-97](src/backend/cuda/memory.cpp:59-97)
[src/backend/opencl/memory.cpp:53-137](src/backend/opencl/memory.cpp:53-137)
[src/backend/cpu/memory.cpp:52-85](src/backend/cpu/memory.cpp:52-85)

### Garbage Collection

```cpp
// Trigger garbage collection
void deviceGC();
```

When memory pressure is high, or when explicitly called via `deviceGC()`, the memory manager will free unused memory back to the system.

Sources:
[include/af/device.h:278-279](include/af/device.h:278-279)
[src/api/c/memory.cpp:345-351](src/api/c/memory.cpp:345-351)

## Best Practices

1. **Use newer APIs**: Prefer `allocV2` and `freeV2` over deprecated `alloc` and `free` functions.

2. **Memory Locking**: Lock memory only when necessary and unlock it as soon as possible to allow the memory manager to optimize memory usage.

3. **Garbage Collection**: Call `deviceGC()` when you anticipate needing more memory for subsequent operations.

4. **Array/Memory Lifecycle**:

```mermaid
flowchart LR
    subgraph "Memory Lifecycle"
        direction TB
        Alloc["allocV2()"] --> Lock["af_lock_array()"]
        Lock --> |"User processing"| Unlock["af_unlock_array()"]
        Unlock --> Free["freeV2()"]
        
        Alloc --> |"No direct access needed"| Free
    end
```

Sources:
[include/af/device.h:105-291](include/af/device.h:105-291)
[src/api/c/memory.cpp:151-215](src/api/c/memory.cpp:151-215)

## Custom Memory Management

For advanced use cases, ArrayFire allows setting custom memory managers:

```cpp
// Create a custom memory manager
af_err af_create_memory_manager(af_memory_manager *manager);

// Set a custom memory manager
af_err af_set_memory_manager(af_memory_manager mgr);

// Reset to default memory manager
af_err af_unset_memory_manager();
```

Custom memory managers can implement specialized memory allocation strategies if the default memory management is not suitable for a particular application.

Sources:
[src/api/c/memory.cpp:392-435](src/api/c/memory.cpp:392-435)

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CMakeModules/AFInstallDirs.cmake](CMakeModules/AFInstallDirs.cmake)
- [CMakeModules/ArrayFireConfig.cmake.in](CMakeModules/ArrayFireConfig.cmake.in)
- [CMakeModules/CPackConfig.cmake](CMakeModules/CPackConfig.cmake)
- [CMakeModules/FindCBLAS.cmake](CMakeModules/FindCBLAS.cmake)
- [CMakeModules/FindFFTW.cmake](CMakeModules/FindFFTW.cmake)
- [CMakeModules/FindFreeImage.cmake](CMakeModules/FindFreeImage.cmake)
- [CMakeModules/FindLAPACKE.cmake](CMakeModules/FindLAPACKE.cmake)
- [CMakeModules/MinBuildTime.cmake](CMakeModules/MinBuildTime.cmake)
- [CMakeModules/platform.cmake](CMakeModules/platform.cmake)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [src/api/c/CMakeLists.txt](src/api/c/CMakeLists.txt)
- [src/api/cpp/CMakeLists.txt](src/api/cpp/CMakeLists.txt)
- [src/api/cpp/meanvar.cpp](src/api/cpp/meanvar.cpp)
- [src/api/unified/CMakeLists.txt](src/api/unified/CMakeLists.txt)
- [src/backend/common/CMakeLists.txt](src/backend/common/CMakeLists.txt)
- [src/backend/cpu/CMakeLists.txt](src/backend/cpu/CMakeLists.txt)
- [src/backend/cpu/kernel/sort_by_key/CMakeLists.txt](src/backend/cpu/kernel/sort_by_key/CMakeLists.txt)
- [src/backend/cuda/CMakeLists.txt](src/backend/cuda/CMakeLists.txt)
- [src/backend/opencl/CMakeLists.txt](src/backend/opencl/CMakeLists.txt)
- [src/backend/opencl/kernel/scan_by_key/CMakeLists.txt](src/backend/opencl/kernel/scan_by_key/CMakeLists.txt)
- [src/backend/opencl/kernel/sort_by_key/CMakeLists.txt](src/backend/opencl/kernel/sort_by_key/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This page documents the build system for ArrayFire, including its architecture, configuration options, and how different components are built and integrated. ArrayFire uses CMake as its build system to configure, build, and install the library across multiple platforms and backends.

## Overview

The ArrayFire build system is responsible for:

- Configuring builds based on user options and detected dependencies
- Managing multiple backend libraries (CPU, CUDA, OpenCL, oneAPI)
- Handling platform-specific requirements
- Installing libraries, headers, and examples
- Creating packages for distribution

## Build System Architecture

The ArrayFire build system follows a hierarchical structure with the root `CMakeLists.txt` file controlling the overall build process and including subdirectory CMakeLists.txt files based on enabled options.

```mermaid
graph TD
    Root["CMakeLists.txt"] --> Common["src/backend/common/CMakeLists.txt"]
    Root --> CAPI["src/api/c/CMakeLists.txt"]
    Root --> CppAPI["src/api/cpp/CMakeLists.txt"]
    Root --> |"AF_BUILD_CPU"| CPU["src/backend/cpu/CMakeLists.txt"]
    Root --> |"AF_BUILD_CUDA"| CUDA["src/backend/cuda/CMakeLists.txt"]
    Root --> |"AF_BUILD_OPENCL"| OpenCL["src/backend/opencl/CMakeLists.txt"]
    Root --> |"AF_BUILD_ONEAPI"| OneAPI["src/backend/oneapi/CMakeLists.txt"]
    Root --> |"AF_BUILD_UNIFIED"| Unified["src/api/unified/CMakeLists.txt"]
    Root --> |"AF_BUILD_EXAMPLES"| Examples["examples/CMakeLists.txt"]
    Root --> |"BUILD_TESTING"| Tests["test/CMakeLists.txt"]
    Root --> |"AF_BUILD_DOCS"| Docs["docs/CMakeLists.txt"]
    
    class Root,CPU,CUDA,OpenCL,OneAPI,Unified emphasis
```

Sources: [CMakeLists.txt:386-410]()

The build system creates several interface targets that are shared between backends:

- `afcommon_interface`: Common backend code
- `c_api_interface`: C API interface
- `cpp_api_interface`: C++ API interface

Each backend (CPU, CUDA, OpenCL, oneAPI) creates its own library target (`afcpu`, `afcuda`, `afopencl`, `afoneapi`) that depends on these interface targets. The unified API (`af`) creates a library that can dynamically load and use any of the backend libraries at runtime.

## Build Configuration Options

The ArrayFire build system provides numerous options for configuring the build. The following table shows the most important options:

| Option | Default | Description |
|--------|---------|-------------|
| `AF_BUILD_CPU` | ON | Build CPU backend |
| `AF_BUILD_CUDA` | Auto | Build CUDA backend if CUDA is found |
| `AF_BUILD_OPENCL` | Auto | Build OpenCL backend if OpenCL is found |
| `AF_BUILD_ONEAPI` | OFF | Build oneAPI backend |
| `AF_BUILD_UNIFIED` | ON | Build unified backend |
| `AF_BUILD_EXAMPLES` | ON | Build examples |
| `AF_BUILD_DOCS` | Auto | Build documentation if Doxygen is found |
| `AF_COMPUTE_LIBRARY` | Auto | Compute library to use (Intel-MKL or FFTW/LAPACK/BLAS) |
| `AF_WITH_NONFREE` | OFF | Build ArrayFire nonfree algorithms |
| `AF_WITH_IMAGEIO` | Auto | Build with image I/O support (requires FreeImage) |
| `AF_WITH_LOGGING` | ON | Build with logging support |
| `AF_WITH_STATIC_MKL` | OFF | Link against static MKL libraries |
| `AF_WITH_STATIC_CUDA_NUMERIC_LIBS` | OFF | Link with static CUDA numeric libraries |
| `AF_WITH_FAST_MATH` | OFF | Use lower precision but high-performance math optimizations |

Sources: [CMakeLists.txt:92-113]()

## Library Targets and their Dependencies

ArrayFire builds several library targets with different dependencies based on the enabled backends.

```mermaid
graph TD
    subgraph "Interface Libraries"
        afcommon["afcommon_interface"]
        c_api["c_api_interface"]
        cpp_api["cpp_api_interface"]
    end
    
    subgraph "Backend Libraries"
        afcpu["afcpu"]
        afcuda["afcuda"]
        afopencl["afopencl"]
        afoneapi["afoneapi"]
    end
    
    subgraph "Unified Library"
        af["af (unified)"]
    end
    
    c_api --> afcommon
    cpp_api --> c_api
    
    afcpu --> c_api
    afcpu --> cpp_api
    afcpu --> afcommon
    
    afcuda --> c_api
    afcuda --> cpp_api
    afcuda --> afcommon
    
    afopencl --> c_api
    afopencl --> cpp_api
    afopencl --> afcommon
    
    afoneapi --> c_api
    afoneapi --> cpp_api
    afoneapi --> afcommon
    
    af --> c_api
    af --> cpp_api
    af --> afcommon
    
    class afcpu,afcuda,afopencl,afoneapi,af emphasis
```

Sources: [src/backend/common/CMakeLists.txt:8-135](), [src/api/c/CMakeLists.txt:8-211](), [src/api/cpp/CMakeLists.txt:2-98](), [src/api/unified/CMakeLists.txt:13-96]()

Each backend library has its own set of external dependencies:

1. **CPU Backend (`afcpu`)**:
   - CBLAS, LAPACKE for linear algebra
   - FFTW for Fourier transforms (or MKL)
   - Threads library

2. **CUDA Backend (`afcuda`)**:
   - CUDA toolkit libraries (cublas, cufft, cusolver)
   - NVRTC for runtime compilation
   - cuDNN (optional)

3. **OpenCL Backend (`afopencl`)**:
   - OpenCL library
   - clFFT for Fourier transforms
   - CLBlast for linear algebra

4. **oneAPI Backend (`afoneapi`)**:
   - Intel oneAPI libraries
   - MKL for linear algebra and Fourier transforms

5. **Unified Backend (`af`)**:
   - Dynamic loading library (dl on Unix, Windows API on Windows)
   - Symbol manager for backend loading

Sources: [src/backend/cpu/CMakeLists.txt:306-341](), [src/backend/cuda/CMakeLists.txt:575-608](), [src/backend/opencl/CMakeLists.txt:528-540](), [src/api/unified/CMakeLists.txt:89-96]()

## Backend Build Process

Let's examine how the CUDA backend is built as an example of a backend-specific build process.

```mermaid
flowchart TD
    subgraph "CUDA Backend Build"
        direction TB
        config["Configure CUDA Options"]
        detect["Detect CUDA Architecture"]
        sources["Collect Source Files"]
        kernels["Process Kernel Templates"]
        link["Link with CUDA Libraries"]
        install["Configure Installation"]
    end
    
    config --> detect
    detect --> sources
    sources --> kernels
    kernels --> link
    link --> install
    
    subgraph "CUDA Libraries"
        cublas["cuBLAS"]
        cufft["cuFFT"]
        cusolver["cuSOLVER"]
        nvrtc["NVRTC"]
    end
    
    link --> cublas
    link --> cufft
    link --> cusolver
    link --> nvrtc
```

Sources: [src/backend/cuda/CMakeLists.txt:245-564](), [src/backend/cuda/CMakeLists.txt:575-608]()

The CUDA backend build process:

1. Configures CUDA-specific options like compute architecture
2. Processes CUDA kernel templates
3. Compiles source files with CUDA compiler
4. Links with CUDA libraries
5. Sets up installation paths

Similar processes occur for the other backends, with backend-specific dependencies and compilation flags.

## Dependency Resolution

ArrayFire uses CMake's `find_package` mechanism as well as custom Find modules to locate dependencies. For some dependencies, it can also download and build them during the configuration phase.

```mermaid
flowchart TD
    start["CMake Configuration"] --> find_ext["Find External Packages"]
    find_ext --> check_deps["Check Dependencies"]
    check_deps --> |"External Found"| use_ext["Use External Package"]
    check_deps --> |"External Not Found"| download["Download & Build Dependency"]
    download --> use_built["Use Built Package"]
    
    subgraph "Find Modules"
        find_mkl["FindMKL.cmake"]
        find_cblas["FindCBLAS.cmake"]
        find_lapacke["FindLAPACKE.cmake"]
        find_fftw["FindFFTW.cmake"]
        find_image["FindFreeImage.cmake"]
    end
    
    find_ext --> find_mkl
    find_ext --> find_cblas
    find_ext --> find_lapacke
    find_ext --> find_fftw
    find_ext --> find_image
```

Sources: [CMakeLists.txt:67-84](), [CMakeModules/FindCBLAS.cmake](), [CMakeModules/FindLAPACKE.cmake](), [CMakeModules/FindFFTW.cmake](), [CMakeModules/FindFreeImage.cmake]()

Key dependence resolution mechanisms:

1. **Standard Dependencies**: Found using CMake's `find_package`
2. **Custom Find Modules**: For libraries that don't provide CMake config files
3. **Downloaded Dependencies**: ArrayFire can download and build some dependencies using `af_dep_check_and_populate`

For example, the CBLAS dependency is found using a custom FindCBLAS.cmake module, which checks for different CBLAS implementations (MKL, OpenBLAS, Apple Accelerate framework).

## Unified Backend and Dynamic Loading

The unified backend (`af`) provides a consistent API regardless of the underlying hardware. It works by dynamically loading the appropriate backend library at runtime.

```mermaid
flowchart TD
    app["User Application"] --> af["af (Unified API)"]
    af --> sym_mgr["Symbol Manager"]
    
    sym_mgr --> |"Load"| backend_cpu["afcpu Library"]
    sym_mgr --> |"Load"| backend_cuda["afcuda Library"]
    sym_mgr --> |"Load"| backend_opencl["afopencl Library"]
    sym_mgr --> |"Load"| backend_oneapi["afoneapi Library"]
    
    subgraph "Backend Selection"
        user_select["User Selection"]
        available["Available Devices"]
        env_var["Environment Variables"]
    end
    
    user_select --> af
    available --> af
    env_var --> af
```

Sources: [src/api/unified/CMakeLists.txt:13-44](), [src/api/unified/symbol_manager.hpp]()

The unified backend:

1. Implements the ArrayFire API
2. Contains a symbol manager that dynamically loads backend libraries
3. Dispatches function calls to the selected backend
4. Provides mechanisms for switching between backends at runtime

The symbol manager is responsible for loading the backend libraries and resolving function symbols.

## Installation and Packaging

ArrayFire's build system configures installation paths and targets for installing libraries, headers, and examples.

```mermaid
flowchart TD
    install["CMake Install"] --> lib["Libraries"]
    install --> headers["Headers"]
    install --> examples["Examples"]
    install --> cmake["CMake Config"]
    
    subgraph "Installation Paths"
        bin["${AF_INSTALL_BIN_DIR}"]
        lib_dir["${AF_INSTALL_LIB_DIR}"]
        inc_dir["${AF_INSTALL_INC_DIR}"]
        example_dir["${AF_INSTALL_EXAMPLE_DIR}"]
        cmake_dir["${AF_INSTALL_CMAKE_DIR}"]
    end
    
    lib --> lib_dir
    headers --> inc_dir
    examples --> example_dir
    cmake --> cmake_dir
    
    subgraph "Packaging"
        cpack["CPack Configuration"]
        package["Create Package"]
    end
    
    install --> cpack
    cpack --> package
```

Sources: [CMakeLists.txt:467-498](), [CMakeModules/AFInstallDirs.cmake](), [CMakeModules/CPackConfig.cmake]()

The installation process:

1. Installs libraries to the configured library directory
2. Installs headers to the include directory
3. Installs examples and documentation
4. Generates and installs CMake config files for finding ArrayFire in other projects

The packaging system uses CPack to create distributable packages (DEB, RPM, NSIS installer, etc.).

## Testing

ArrayFire includes a testing framework based on Google Test. Tests can be built and run using the standard CTest commands.

```mermaid
flowchart TD
    test["make_test Function"] --> |"For Each Backend"| create["Create Test Target"]
    create --> compile["Compile Test"]
    compile --> register["Register with CTest"]
    
    subgraph "Test Execution"
        ctest["CTest Runner"]
        gtest["Google Test Framework"]
    end
    
    register --> ctest
    ctest --> gtest
```

Sources: [test/CMakeLists.txt:192-280]()

The testing system:

1. Uses the `make_test` function to create test targets for each enabled backend
2. Compiles tests with appropriate flags and libraries
3. Registers tests with CTest
4. Provides options for running tests with different backends

## Platform-Specific Considerations

The build system includes several platform-specific configurations:

1. **Windows**:
   - Uses MSVC compiler flags
   - Handles Windows-specific library names and paths
   - Creates NSIS installers for distribution

2. **macOS**:
   - Supports framework builds
   - Configures appropriate library paths
   - Handles Apple Accelerate framework

3. **Linux**:
   - Sets appropriate compiler flags
   - Creates DEB/RPM packages for distribution
   - Configures library paths for standard Linux directories

Sources: [CMakeLists.txt:437-441](), [CMakeModules/platform.cmake]()

## Summary

ArrayFire's build system is a comprehensive CMake-based system that supports multiple backends, platforms, and configuration options. It handles dependency resolution, compiles backend-specific code, creates a unified API, and configures installation and packaging.

Key features:
- Support for multiple backends (CPU, CUDA, OpenCL, oneAPI)
- Unified API for consistent programming experience
- Flexible configuration options
- Robust dependency management
- Cross-platform support
- Comprehensive testing framework

For more details on using the ArrayFire libraries in your own projects, see the CMake configuration examples in the ArrayFire documentation.

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CMakeModules/AFInstallDirs.cmake](CMakeModules/AFInstallDirs.cmake)
- [CMakeModules/AFconfigure_deps_vars.cmake](CMakeModules/AFconfigure_deps_vars.cmake)
- [CMakeModules/ArrayFireConfig.cmake.in](CMakeModules/ArrayFireConfig.cmake.in)
- [CMakeModules/CPackConfig.cmake](CMakeModules/CPackConfig.cmake)
- [CMakeModules/InternalUtils.cmake](CMakeModules/InternalUtils.cmake)
- [CMakeModules/boost_package.cmake](CMakeModules/boost_package.cmake)
- [CMakeModules/compilers.h](CMakeModules/compilers.h)
- [CMakeModules/platform.cmake](CMakeModules/platform.cmake)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [src/api/c/CMakeLists.txt](src/api/c/CMakeLists.txt)
- [src/api/cpp/CMakeLists.txt](src/api/cpp/CMakeLists.txt)
- [src/api/cpp/meanvar.cpp](src/api/cpp/meanvar.cpp)
- [src/api/unified/CMakeLists.txt](src/api/unified/CMakeLists.txt)
- [src/backend/common/CMakeLists.txt](src/backend/common/CMakeLists.txt)
- [src/backend/common/complex.hpp](src/backend/common/complex.hpp)
- [src/backend/common/half.hpp](src/backend/common/half.hpp)
- [src/backend/common/unique_handle.hpp](src/backend/common/unique_handle.hpp)
- [src/backend/cpu/CMakeLists.txt](src/backend/cpu/CMakeLists.txt)
- [src/backend/cpu/kernel/ireduce.hpp](src/backend/cpu/kernel/ireduce.hpp)
- [src/backend/cpu/kernel/sort_by_key/CMakeLists.txt](src/backend/cpu/kernel/sort_by_key/CMakeLists.txt)
- [src/backend/cpu/math.cpp](src/backend/cpu/math.cpp)
- [src/backend/cpu/math.hpp](src/backend/cpu/math.hpp)
- [src/backend/cuda/CMakeLists.txt](src/backend/cuda/CMakeLists.txt)
- [src/backend/cuda/compile_module.cpp](src/backend/cuda/compile_module.cpp)
- [src/backend/cuda/kernel/scan_by_key/CMakeLists.txt](src/backend/cuda/kernel/scan_by_key/CMakeLists.txt)
- [src/backend/cuda/kernel/thrust_sort_by_key/CMakeLists.txt](src/backend/cuda/kernel/thrust_sort_by_key/CMakeLists.txt)
- [src/backend/cuda/kernel/thrust_sort_by_key/thrust_sort_by_key_impl.cu](src/backend/cuda/kernel/thrust_sort_by_key/thrust_sort_by_key_impl.cu)
- [src/backend/cuda/math.hpp](src/backend/cuda/math.hpp)
- [src/backend/cuda/minmax_op.hpp](src/backend/cuda/minmax_op.hpp)
- [src/backend/oneapi/math.cpp](src/backend/oneapi/math.cpp)
- [src/backend/oneapi/math.hpp](src/backend/oneapi/math.hpp)
- [src/backend/opencl/CMakeLists.txt](src/backend/opencl/CMakeLists.txt)
- [src/backend/opencl/kernel/names.hpp](src/backend/opencl/kernel/names.hpp)
- [src/backend/opencl/kernel/ops.cl](src/backend/opencl/kernel/ops.cl)
- [src/backend/opencl/kernel/scan_by_key/CMakeLists.txt](src/backend/opencl/kernel/scan_by_key/CMakeLists.txt)
- [src/backend/opencl/kernel/sort_by_key/CMakeLists.txt](src/backend/opencl/kernel/sort_by_key/CMakeLists.txt)
- [src/backend/opencl/math.cpp](src/backend/opencl/math.cpp)
- [src/backend/opencl/math.hpp](src/backend/opencl/math.hpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This page documents the CMake build system used by ArrayFire, focusing on build options, backend configuration, dependency management, and installation settings. For information about the ArrayFire architecture, see [Overview](#1).

## Build System Overview

ArrayFire uses CMake as its build system generator to create platform-specific build files (Makefiles, Visual Studio projects, etc.). The minimum required version is 3.16.3 for most configurations, with 3.20 required for the oneAPI backend.

```mermaid
graph TD
    Main["Root CMakeLists.txt"] --> BackendSelection["Backend Selection"]
    Main --> DependencyMgmt["Dependency Management"]
    Main --> InstallConfig["Installation Configuration"] 
    Main --> PackageConfig["Package Configuration"]
    
    BackendSelection --> CPUBackend["CPU Backend\n(AF_BUILD_CPU)"]
    BackendSelection --> CUDABackend["CUDA Backend\n(AF_BUILD_CUDA)"]
    BackendSelection --> OpenCLBackend["OpenCL Backend\n(AF_BUILD_OPENCL)"]
    BackendSelection --> OneAPIBackend["oneAPI Backend\n(AF_BUILD_ONEAPI)"]
    BackendSelection --> UnifiedBackend["Unified Backend\n(AF_BUILD_UNIFIED)"]
    
    CPUBackend --> CPUCMake["src/backend/cpu/CMakeLists.txt"]
    CUDABackend --> CUDACMake["src/backend/cuda/CMakeLists.txt"]
    OpenCLBackend --> OpenCLCMake["src/backend/opencl/CMakeLists.txt"]
    OneAPIBackend --> OneAPICMake["src/backend/oneapi/CMakeLists.txt"]
    UnifiedBackend --> UnifiedCMake["src/api/unified/CMakeLists.txt"]
    
    DependencyMgmt --> ExternalDeps["External Dependencies"]
    DependencyMgmt --> InternalDeps["Internal Dependencies"]
    
    ExternalDeps --> CUDA["CUDA"]
    ExternalDeps --> OpenCL["OpenCL"]
    ExternalDeps --> MKL["Intel MKL"]
    ExternalDeps --> FFTW["FFTW"]
    ExternalDeps --> BLAS["BLAS/LAPACK"]
    
    InternalDeps --> Forge["Forge (Visualization)"]
    InternalDeps --> spdlog["spdlog (Logging)"]
    InternalDeps --> GoogleTest["GoogleTest (Testing)"]
    
    InstallConfig --> InstallDirs["Installation Directories"]
    InstallConfig --> Components["Installation Components"]
    
    PackageConfig --> ImportedTargets["Imported Targets"]
```

Sources: [CMakeLists.txt:1-703](), [src/backend/common/CMakeLists.txt:1-143](), [CMakeModules/InternalUtils.cmake:1-289]()

## Basic Build Instructions

To build ArrayFire with default options:

```bash
mkdir build && cd build
cmake ..
cmake --build . --config Release
```

To install ArrayFire:

```bash
cmake --install .
```

## Configuration Options

ArrayFire provides numerous CMake options to control the build configuration. These options can be set using CMake's `-D` flag, e.g., `cmake -DAF_BUILD_CUDA=OFF ..`.

### Backend Selection Options

| Option | Description | Default |
|--------|-------------|---------|
| `AF_BUILD_CPU` | Build CPU backend | ON |
| `AF_BUILD_CUDA` | Build CUDA backend | ON if CUDA found |
| `AF_BUILD_OPENCL` | Build OpenCL backend | ON if OpenCL found |
| `AF_BUILD_ONEAPI` | Build oneAPI backend | OFF |
| `AF_BUILD_UNIFIED` | Build unified backend | ON |

Sources: [CMakeLists.txt:92-101]()

### Feature Options

| Option | Description | Default |
|--------|-------------|---------|
| `AF_WITH_NONFREE` | Include non-free algorithms | OFF |
| `AF_WITH_LOGGING` | Enable logging support | ON |
| `AF_WITH_STACKTRACE` | Include stack traces in errors | ON |
| `AF_CACHE_KERNELS_TO_DISK` | Cache compiled kernels to disk | ON |
| `AF_WITH_STATIC_MKL` | Link with static MKL libraries | OFF |
| `AF_WITH_STATIC_CUDA_NUMERIC_LIBS` | Link CUDA backend with static numeric libraries | OFF |
| `AF_WITH_FAST_MATH` | Use aggressive floating-point optimizations | OFF |
| `AF_WITH_IMAGEIO` | Build with image I/O support | ON if FreeImage found |

Sources: [CMakeLists.txt:103-112](), [CMakeLists.txt:157-166]()

### Compute Library Selection

```mermaid
graph TD
    ComputeLib["AF_COMPUTE_LIBRARY Options"] --> MKL["Intel-MKL"]
    ComputeLib --> FFTW["FFTW/LAPACK/BLAS"]
    
    MKL --> CPUMath["CPU Math Operations"]
    MKL --> OpenCLMath["OpenCL Math Acceleration"]
    MKL --> MKLOptions["MKL Options"]
    
    MKLOptions --> ThreadLayer["MKL_THREAD_LAYER"]
    MKLOptions --> StaticLink["AF_WITH_STATIC_MKL"]
    
    FFTW --> FFTWLib["FFTW Library\n(FFT Operations)"]
    FFTW --> BLASLib["CBLAS Library\n(Linear Algebra)"]
    FFTW --> LAPACKLib["LAPACK Library\n(Advanced Linear Algebra)"]
```

The `AF_COMPUTE_LIBRARY` option selects which computational libraries to use:
- `Intel-MKL`: Uses Intel's Math Kernel Library (default if available)
- `FFTW/LAPACK/BLAS`: Uses open-source alternatives

Sources: [CMakeLists.txt:151-154](), [CMakeLists.txt:119-146]()

## Backend-Specific Configuration

Each backend has its own CMakeLists.txt file with specialized configuration settings.

### CPU Backend

The CPU backend (`src/backend/cpu/CMakeLists.txt`) can use either Intel MKL or FFTW/LAPACK/BLAS for numerical operations.

Key configuration aspects:
- Threading via standard C++ threading library
- SIMD optimizations when available
- Choice between MKL and FFTW/LAPACK/BLAS libraries

```cmake
if(BUILD_WITH_MKL)
  target_compile_definitions(afcpu PRIVATE USE_MKL)
  # MKL configuration
else()
  target_link_libraries(afcpu
    PRIVATE
      ${CBLAS_LIBRARIES}
      FFTW::FFTW
      FFTW::FFTWF
    )
  # LAPACK configuration
endif()
```

Sources: [src/backend/cpu/CMakeLists.txt:1-363](), [src/backend/cpu/CMakeLists.txt:314-341]()

### CUDA Backend

The CUDA backend (`src/backend/cuda/CMakeLists.txt`) requires NVIDIA's CUDA toolkit (minimum version 10.2).

```mermaid
graph TD
    CUDABackend["CUDA Backend Configuration"] --> CUDADetection["CUDA Toolkit Detection"]
    CUDABackend --> ArchDetection["GPU Architecture Detection"]
    CUDABackend --> NumericLibs["NVIDIA Numeric Libraries"]
    CUDABackend --> JITSystem["JIT Compilation System"]
    
    CUDADetection --> NVCC["NVCC Compiler Setup"]
    ArchDetection --> ComputeArch["Compute Architecture Setting"]
    ArchDetection --> PTXGen["PTX Code Generation"]
    
    NumericLibs --> cuBLAS["cuBLAS\n(Linear Algebra)"]
    NumericLibs --> cuFFT["cuFFT\n(FFT)"]
    NumericLibs --> cuSPARSE["cuSPARSE\n(Sparse Matrices)"]
    NumericLibs --> cuSOLVER["cuSOLVER\n(Equation Solving)"]
    NumericLibs --> cuDNN["cuDNN\n(Optional, Deep Learning)"]
    
    JITSystem --> NVRTC["NVRTC\n(Runtime Compilation)"]
    JITSystem --> KernelHeaders["Kernel Headers"]
```

Configuration highlights:
- CUDA compute architecture detection using `af_detect_and_set_cuda_architectures`
- Integration with NVIDIA libraries (cuBLAS, cuFFT, cuSOLVER, cuSPARSE)
- Optional cuDNN integration (`AF_WITH_CUDNN`)
- JIT compilation system using NVRTC
- Static or dynamic CUDA numeric library linking (`AF_WITH_STATIC_CUDA_NUMERIC_LIBS`)

Sources: [src/backend/cuda/CMakeLists.txt:1-924](), [src/backend/cuda/compile_module.cpp:1-685]()

### OpenCL Backend

The OpenCL backend (`src/backend/opencl/CMakeLists.txt`) provides cross-platform GPU acceleration.

```mermaid
graph TD
    OpenCLBackend["OpenCL Backend Configuration"] --> OpenCLDetection["OpenCL Library Detection"]
    OpenCLBackend --> KernelManagement["Kernel Management"]
    OpenCLBackend --> CLLibraries["OpenCL Libraries"]
    
    OpenCLDetection --> Version["OpenCL Version Check"]
    KernelManagement --> KernelToString["file_to_string Conversion"]
    KernelManagement --> RuntimeCompilation["Runtime Compilation"]
    
    CLLibraries --> clFFT["clFFT\n(FFT Operations)"]
    CLLibraries --> clBLAST["clBLAST\n(Linear Algebra)"]
    CLLibraries --> MAGMA["MAGMA\n(Linear Algebra)"]
```

Configuration highlights:
- OpenCL library and header detection
- Kernel string management system with `file_to_string` for runtime compilation
- Integration with clFFT and clBLAST libraries
- Support for various OpenCL platforms (AMD, NVIDIA, Intel)

Sources: [src/backend/opencl/CMakeLists.txt:1-671](), [src/backend/opencl/kernel/sort_by_key/CMakeLists.txt:1-86](), [src/backend/opencl/kernel/scan_by_key/CMakeLists.txt:1-89]()

### Unified Backend

The unified backend (`src/api/unified/CMakeLists.txt`) provides a single API that can dynamically select between available backends at runtime.

```mermaid
graph TD
    UnifiedBackend["Unified Backend"] --> SymbolManager["Symbol Manager\n(symbol_manager.hpp)"]
    UnifiedBackend --> DynamicDispatch["Dynamic Dispatch"]
    
    SymbolManager --> DynamicLoading["Dynamic Library Loading"]
    SymbolManager --> SymbolLookup["Symbol Resolution"]
    
    DynamicLoading --> CPULib["libafcpu"]
    DynamicLoading --> CUDALib["libafcuda"]
    DynamicLoading --> OpenCLLib["libafopencl"]
    DynamicLoading --> OneAPILib["libafoneapi"]
    
    DynamicDispatch --> BackendSelection["Backend Selection API"]
    DynamicDispatch --> FunctionDispatch["Per-Function Dispatch"]
```

Configuration highlights:
- Dynamic loading of backend libraries
- Symbol management system
- Platform-specific module loading (Windows vs. Unix)

Sources: [src/api/unified/CMakeLists.txt:1-135]()

## JIT Compilation System

ArrayFire uses Just-In-Time (JIT) compilation for many operations, especially in the CUDA and OpenCL backends:

```mermaid
graph TD
    JITSystem["JIT Compilation System"] --> AST["AST Building"]
    JITSystem --> CodeGen["Code Generation"]
    JITSystem --> Caching["Kernel Caching"]
    
    AST --> Nodes["Node Classes\n(Unary, Binary, etc.)"]
    AST --> TreeBuilding["Expression Tree Building"]
    
    CodeGen --> CUDAGen["CUDA Code Generation\n(NVRTC)"]
    CodeGen --> OpenCLGen["OpenCL Code Generation"]
    
    Caching --> MemCache["In-Memory Cache"]
    Caching --> DiskCache["Disk Cache\n(AF_CACHE_KERNELS_TO_DISK)"]
```

The `AF_CACHE_KERNELS_TO_DISK` option controls whether compiled kernels are cached to disk for reuse, which can significantly improve startup performance.

Sources: [src/backend/cuda/compile_module.cpp:1-685](), [CMakeLists.txt:106]()

## Dependency Management

ArrayFire has a sophisticated dependency management system. It first tries to find dependencies using CMake's `find_package()` and can download and build them from source if needed.

### External Dependencies

Key dependencies found using `find_package()`:

| Dependency | Required By | Purpose |
|------------|-------------|---------|
| CUDA (≥10.2) | CUDA backend | GPU computing on NVIDIA GPUs |
| cuDNN (≥4.0) | CUDA backend (optional) | Deep learning primitives |
| OpenCL (≥1.2) | OpenCL backend | Cross-platform GPU computing |
| FreeImage | Image I/O | Loading and saving images |
| FFTW | CPU backend | Fast Fourier transforms |
| CBLAS | CPU backend | Basic linear algebra |
| LAPACKE | CPU backend | Linear algebra |
| MKL | CPU/OpenCL backends | Intel's math kernel library |
| Boost (≥1.70) | All backends | Various utilities |

Sources: [CMakeLists.txt:67-84](), [CMakeModules/boost_package.cmake:1-68]()

### Internal Dependencies

If external dependencies aren't found, ArrayFire can download and build them:

```cmake
af_dep_check_and_populate(${spdlog_prefix}
  URI https://github.com/gabime/spdlog.git
  REF v1.9.2
)
```

Key internal dependencies:
- spdlog (Logging)
- fmt (String formatting)
- span-lite (C++20 span implementation)
- Forge (Visualization)
- GoogleTest (Testing)
- Boost.Compute (OpenCL utilities)

Sources: [CMakeLists.txt:272-298](), [test/CMakeLists.txt:24-57]()

## Installation Configuration

ArrayFire's installation is controlled by several variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `AF_INSTALL_BIN_DIR` | Installation path for executables | "lib" |
| `AF_INSTALL_LIB_DIR` | Installation path for libraries | "lib" or CMAKE_INSTALL_LIBDIR |
| `AF_INSTALL_INC_DIR` | Installation path for headers | "include" |
| `AF_INSTALL_EXAMPLE_DIR` | Installation path for examples | "examples" |
| `AF_INSTALL_CMAKE_DIR` | Installation path for CMake files | "cmake" |

Additional installation options:

| Option | Description | Default |
|--------|-------------|---------|
| `AF_INSTALL_STANDALONE` | Include all dependencies in installation | OFF |
| `AF_BUILD_FRAMEWORK` | Build as an Apple framework (macOS) | OFF |

Sources: [CMakeModules/AFInstallDirs.cmake:1-33](), [CMakeLists.txt:168-175]()

## Using ArrayFire in Other Projects

ArrayFire generates CMake configuration files that allow other projects to use it with `find_package()`:

```mermaid
graph TD
    UserProject["User CMake Project"] --> FindPackage["find_package(ArrayFire)"]
    FindPackage --> AFConfig["ArrayFireConfig.cmake"]
    
    AFConfig --> Targets["Imported Targets"]
    
    Targets --> AF["ArrayFire::af\n(Unified)"]
    Targets --> AFCPU["ArrayFire::afcpu\n(CPU)"]
    Targets --> AFCUDA["ArrayFire::afcuda\n(CUDA)"]
    Targets --> AFOpenCL["ArrayFire::afopencl\n(OpenCL)"]
    Targets --> AFOneAPI["ArrayFire::afoneapi\n(oneAPI)"]
```

### Modern CMake Usage

```cmake
find_package(ArrayFire REQUIRED)
add_executable(myapp main.cpp)
target_link_libraries(myapp PRIVATE ArrayFire::afcuda)  # Or any other backend
```

The configuration file is generated from a template and installed to `${AF_INSTALL_CMAKE_DIR}`:

```cmake
configure_package_config_file(
  ${ArrayFire_SOURCE_DIR}/CMakeModules/ArrayFireConfig.cmake.in
  cmake/install/ArrayFireConfig.cmake
  INSTALL_DESTINATION "${AF_INSTALL_CMAKE_DIR}"
  PATH_VARS INCLUDE_DIRS CMAKE_DIR
)
```

Sources: [CMakeLists.txt:516-535](), [CMakeModules/ArrayFireConfig.cmake.in:1-193]()

## Testing Configuration

The testing system is configured in `test/CMakeLists.txt` and uses Google Test:

```cmake
find_package(GTest)
if(NOT TARGET GTest::gtest)
  af_dep_check_and_populate(${gtest_prefix}
    URI https://github.com/google/googletest.git
    REF release-1.12.1
  )
  # ... gtest configuration ...
endif()
```

Key features:
- Tests are built for each enabled backend
- The `make_test` function creates test executables for each backend
- `AF_CTEST_SEPARATED` option controls whether tests run separately in CTest
- `AF_TEST_WITH_MTX_FILES` enables tests using larger matrix market files

Sources: [test/CMakeLists.txt:1-517]()

## Packaging Configuration

ArrayFire includes CMake configuration for building packages (installers):

```cmake
set(CPACK_GENERATOR "STGZ;TGZ" CACHE STRING "STGZ;TGZ;DEB;RPM;productbuild")
set(CPACK_PACKAGE_NAME "${LIBRARY_NAME}")
set(CPACK_PACKAGE_VENDOR "${VENDOR_NAME}")
# ... more CPack settings ...
```

Platform-specific packaging is supported:
- NSIS installers on Windows
- DEB/RPM packages on Linux
- macOS packages

Sources: [CMakeModules/CPackConfig.cmake:1-147]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CMakeModules/AFInstallDirs.cmake](CMakeModules/AFInstallDirs.cmake)
- [CMakeModules/ArrayFireConfig.cmake.in](CMakeModules/ArrayFireConfig.cmake.in)
- [CMakeModules/CPackConfig.cmake](CMakeModules/CPackConfig.cmake)
- [CMakeModules/FindCBLAS.cmake](CMakeModules/FindCBLAS.cmake)
- [CMakeModules/FindFFTW.cmake](CMakeModules/FindFFTW.cmake)
- [CMakeModules/FindFreeImage.cmake](CMakeModules/FindFreeImage.cmake)
- [CMakeModules/FindLAPACKE.cmake](CMakeModules/FindLAPACKE.cmake)
- [CMakeModules/MinBuildTime.cmake](CMakeModules/MinBuildTime.cmake)
- [CMakeModules/platform.cmake](CMakeModules/platform.cmake)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [src/api/c/CMakeLists.txt](src/api/c/CMakeLists.txt)
- [src/api/cpp/CMakeLists.txt](src/api/cpp/CMakeLists.txt)
- [src/api/cpp/meanvar.cpp](src/api/cpp/meanvar.cpp)
- [src/api/unified/CMakeLists.txt](src/api/unified/CMakeLists.txt)
- [src/backend/common/CMakeLists.txt](src/backend/common/CMakeLists.txt)
- [src/backend/cpu/CMakeLists.txt](src/backend/cpu/CMakeLists.txt)
- [src/backend/cpu/kernel/sort_by_key/CMakeLists.txt](src/backend/cpu/kernel/sort_by_key/CMakeLists.txt)
- [src/backend/cuda/CMakeLists.txt](src/backend/cuda/CMakeLists.txt)
- [src/backend/opencl/CMakeLists.txt](src/backend/opencl/CMakeLists.txt)
- [src/backend/opencl/kernel/scan_by_key/CMakeLists.txt](src/backend/opencl/kernel/scan_by_key/CMakeLists.txt)
- [src/backend/opencl/kernel/sort_by_key/CMakeLists.txt](src/backend/opencl/kernel/sort_by_key/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This document describes the external libraries and dependencies used by ArrayFire, how they're configured during the build process, and the relationship between different backends and their specific dependencies.

## Overview

ArrayFire relies on several external libraries to provide its functionality across different backends (CPU, CUDA, OpenCL, and oneAPI). Dependencies can be categorized into:

- **Core dependencies**: Required regardless of which backends are enabled
- **Backend-specific dependencies**: Required only for specific backends
- **Optional dependencies**: Enhance functionality but aren't strictly required
- **Build-time dependencies**: Used only during build process

The build system uses CMake to detect, configure, and optionally download dependencies as needed.

Sources: [CMakeLists.txt:67-86](), [CMakeLists.txt:238-251]()

## Dependency Management System

ArrayFire uses a flexible dependency management system that:

1. Searches for libraries on the system
2. Optionally downloads and builds missing dependencies
3. Provides configuration options to use specific versions/builds of dependencies

```mermaid
flowchart TD
    CMake["CMake Configure Process"]
    FindPackage["find_package() Calls"]
    Fallback["Fallback Mechanisms"]
    BuildSystem["Build System"]
    
    CMake --> |"Searches for dependencies"| FindPackage
    FindPackage --> |"If found"| BuildSystem
    FindPackage --> |"If not found"| Fallback
    Fallback --> |"Downloads & builds"| BuildSystem
    
    OptExternal["AF_WITH_EXTERNAL_PACKAGES_ONLY"]
    OptStatic["Static Library Options<br/>(MKL, CUDA, FreeImage)"]
    
    OptExternal -->|"Controls"| Fallback
    OptStatic -->|"Affects"| FindPackage
```

The `AF_WITH_EXTERNAL_PACKAGES_ONLY` option prevents the build system from downloading and building missing dependencies. When enabled, it will fail if a required dependency is not found.

Sources: [CMakeLists.txt:49-52](), [src/api/c/CMakeLists.txt:173-186](), [CMakeLists.txt:263-299]()

## Core Dependencies

These libraries are needed regardless of which backends are enabled:

| Dependency | Purpose | CMake Variable | Required |
|------------|---------|---------------|----------|
| Boost | Utility functions | `Boost_FOUND` | Yes |
| spdlog | Logging | - | Yes, built if not found |
| fmt | String formatting | - | Optional |
| Threads | Multithreading | `Threads_FOUND` | Yes |
| FreeImage | Image I/O | `FreeImage_FOUND` | Optional |
| glad | OpenGL loading | - | Built if not found |
| span-lite | C++20 span | - | Built if not found |

### Build System Core Dependencies

```mermaid
graph TD
    AF["ArrayFire Core"]
    
    Boost["Boost"]
    SPDLOG["spdlog"]
    FMT["fmt"]
    GLAD["glad / OpenGL"]
    FI["FreeImage"]
    SPAN["span-lite"]
    
    AF --> Boost
    AF --> SPDLOG
    AF --> SPAN
    AF --> GLAD
    
    SPDLOG --> FMT
    
    AF -.-> |"Optional"| FI
```

Sources: [CMakeLists.txt:72-86](), [CMakeLists.txt:262-333](), [src/api/c/CMakeLists.txt:173-186]()

## Backend-Specific Dependencies

Each backend has its own set of dependencies that are only needed when that backend is enabled.

### CPU Backend Dependencies

The CPU backend relies on standard mathematical libraries:

| Dependency | Purpose | Configuration Option |
|------------|---------|----------------------|
| FFTW | Fast Fourier Transforms | Used when MKL not available |
| CBLAS | BLAS implementation | Used when MKL not available |
| LAPACK/LAPACKE | Linear algebra | Used when MKL not available |
| Intel MKL | Optimized math (optional) | `AF_COMPUTE_LIBRARY=Intel-MKL` |

```mermaid
graph TD
    AFCPU["CPU Backend (afcpu)"]
    
    subgraph "Math Libraries"
        direction TB
        MKL["Intel MKL"] 
        FFTW_CBLAS["FFTW + CBLAS + LAPACK"]
    end
    
    AFCPU --> |"AF_COMPUTE_LIBRARY=Intel-MKL"| MKL
    AFCPU --> |"AF_COMPUTE_LIBRARY=FFTW/LAPACK/BLAS"| FFTW_CBLAS
    
    Threads["Threads"]
    AFCPU --> Threads
```

The CPU backend can use either Intel MKL or a combination of FFTW, CBLAS, and LAPACK. The choice is controlled by the `AF_COMPUTE_LIBRARY` build option.

Sources: [CMakeLists.txt:151-154](), [src/backend/cpu/CMakeLists.txt:314-341](), [CMakeLists.txt:244-246]()

### CUDA Backend Dependencies

The CUDA backend leverages NVIDIA libraries:

| Dependency | Purpose | Optional? |
|------------|---------|-----------|
| CUDA Toolkit | Base CUDA support | Required |
| cuBLAS | BLAS operations | Required |
| cuFFT | Fast Fourier Transforms | Required |
| cuSolver | Linear algebra | Required |
| cuSparse | Sparse matrix operations | Required |
| cuDNN | Deep learning | Optional |
| nvrtc | Runtime compilation | Required |
| CUB | CUDA utilities | Required for CUDA <11 |

```mermaid
graph TD
    AFCUDA["CUDA Backend (afcuda)"]
    
    CUDA["CUDA Toolkit"]
    CUBLAS["cuBLAS"]
    CUFFT["cuFFT"]
    CUSOLVER["cuSolver"]
    CUSPARSE["cuSparse"]
    NVRTC["NVRTC"]
    CUDNN["cuDNN"]
    CUB["CUB"] 
    
    AFCUDA --> CUDA
    AFCUDA --> CUBLAS
    AFCUDA --> CUFFT
    AFCUDA --> CUSOLVER
    AFCUDA --> CUSPARSE
    AFCUDA --> NVRTC
    AFCUDA -.-> |"Optional"| CUDNN
    AFCUDA -.-> |"CUDA < 11"| CUB
```

The CUDA backend dependencies are needed at both compile time and runtime. The build system provides options to use static versions of these libraries.

Sources: [src/backend/cuda/CMakeLists.txt:13-131](), [src/backend/cuda/CMakeLists.txt:575-614]()

### OpenCL Backend Dependencies

The OpenCL backend uses:

| Dependency | Purpose | Build Option |
|------------|---------|--------------|
| OpenCL | Base OpenCL support | Required |
| clFFT | Fast Fourier Transforms | Built if not found |
| CLBlast | BLAS operations | Built if not found |
| CPU Math Libraries | Linear algebra fallback | Needed for certain operations |

```mermaid
graph TD
    AFOPENCL["OpenCL Backend (afopencl)"]
    
    OCL["OpenCL"]
    CLFFT["clFFT"]
    CLBLAST["CLBlast"]
    
    CPU_LIBS["CPU Math Libraries<br/>(same as CPU Backend)"]
    
    AFOPENCL --> OCL
    AFOPENCL --> CLFFT
    AFOPENCL --> CLBLAST
    AFOPENCL --> CPU_LIBS
```

The OpenCL backend requires CPU math libraries for operations not implemented in OpenCL. It follows the same configuration as the CPU backend for these libraries.

Sources: [src/backend/opencl/CMakeLists.txt:8-13](), [src/backend/opencl/CMakeLists.txt:528-616]()

## Build Configuration Options

ArrayFire provides several CMake options to control dependency usage:

| Option | Description | Default |
|--------|-------------|---------|
| `AF_COMPUTE_LIBRARY` | Math library to use (`Intel-MKL` or `FFTW/LAPACK/BLAS`) | MKL if found, otherwise FFTW/LAPACK/BLAS |
| `AF_WITH_STATIC_MKL` | Link against static MKL libraries | OFF |
| `AF_WITH_STATIC_CUDA_NUMERIC_LIBS` | Link libafcuda with static libraries | OFF |
| `AF_WITH_STATIC_FREEIMAGE` | Use static FreeImage library | OFF |
| `AF_WITH_EXTERNAL_PACKAGES_ONLY` | Don't download/build missing dependencies | OFF |
| `AF_INSTALL_STANDALONE` | Include dependencies in install package | OFF |
| `AF_WITH_CUDNN` | Use cuDNN for convolveNN functions | Enabled if cuDNN found |
| `AF_WITH_IMAGEIO` | Enable image I/O (FreeImage) | Enabled if FreeImage found |

```mermaid
flowchart TD
    CM["CMake Configure"]
    
    subgraph "Backend Selection"
        AF_BUILD_CPU["AF_BUILD_CPU"]
        AF_BUILD_CUDA["AF_BUILD_CUDA"]
        AF_BUILD_OPENCL["AF_BUILD_OPENCL"]
        AF_BUILD_ONEAPI["AF_BUILD_ONEAPI"]
    end
    
    subgraph "Dependency Options"
        AF_COMPUTE_LIBRARY["AF_COMPUTE_LIBRARY"]
        AF_WITH_STATIC_MKL["AF_WITH_STATIC_MKL"]
        AF_WITH_STATIC_CUDA["AF_WITH_STATIC_CUDA_NUMERIC_LIBS"]
        AF_WITH_EXTERNAL["AF_WITH_EXTERNAL_PACKAGES_ONLY"]
    end
    
    CM --> AF_BUILD_CPU
    CM --> AF_BUILD_CUDA
    CM --> AF_BUILD_OPENCL
    CM --> AF_BUILD_ONEAPI
    
    CM --> AF_COMPUTE_LIBRARY
    CM --> AF_WITH_STATIC_MKL
    CM --> AF_WITH_STATIC_CUDA
    CM --> AF_WITH_EXTERNAL
    
    AF_BUILD_CPU --> |"Enables"| CPU_DEPS["CPU Dependencies"]
    AF_BUILD_CUDA --> |"Enables"| CUDA_DEPS["CUDA Dependencies"]
    AF_BUILD_OPENCL --> |"Enables"| OPENCL_DEPS["OpenCL Dependencies"]
    
    AF_COMPUTE_LIBRARY --> CPU_DEPS
    AF_WITH_STATIC_MKL --> CPU_DEPS
    AF_WITH_STATIC_CUDA --> CUDA_DEPS
```

Sources: [CMakeLists.txt:91-112](), [CMakeLists.txt:151-154](), [CMakeLists.txt:174-176]()

## Dependency Search Paths

ArrayFire looks for dependencies in:

1. Standard system paths
2. Paths specified by environment variables 
3. Custom paths specified through CMake variables

On different platforms, the build system checks specific common locations:

| Platform | Paths Checked |
|----------|---------------|
| Windows | Program Files directories, registry |
| macOS | /opt paths, frameworks |
| Linux | /usr/lib, /usr/local/lib |

Each dependency has its own find module that implements the search logic. For example:

- `FindLAPACKE.cmake` - Finds LAPACKE libraries
- `FindCBLAS.cmake` - Finds CBLAS implementation
- `FindFFTW.cmake` - Finds FFTW libraries
- `FindFreeImage.cmake` - Finds FreeImage library

Sources: [CMakeModules/FindLAPACKE.cmake](), [CMakeModules/FindCBLAS.cmake](), [CMakeModules/FindFFTW.cmake](), [CMakeModules/FindFreeImage.cmake]()

## Standalone Installation

ArrayFire can create standalone packages that include dependencies with the `AF_INSTALL_STANDALONE` option. This is useful for:

1. Creating self-contained distributions
2. Ensuring binary compatibility
3. Simplifying deployment

When enabled, the build system:
1. Collects dependencies into the package
2. Sets appropriate runtime paths 
3. Configures components for packaging systems like NSIS, DEB

```mermaid
flowchart TD
    Build["Build Process"]
    Install["Install Step"]
    Package["Package Creation"]
    
    Build --> Install
    Install --> Package
    
    AF_INSTALL_STANDALONE["AF_INSTALL_STANDALONE"] --> Install
    
    subgraph "Dependency Collection"
        CUDA_DEPS["CUDA Dependencies"]
        OPENCL_DEPS["OpenCL Dependencies"]
        MKL_DEPS["MKL Dependencies"]
        GENERAL_DEPS["General Dependencies"]
    end
    
    Install --> CUDA_DEPS
    Install --> OPENCL_DEPS
    Install --> MKL_DEPS
    Install --> GENERAL_DEPS
```

The specific dependencies included depend on which backends are enabled.

Sources: [CMakeLists.txt:419-442](), [src/backend/cuda/CMakeLists.txt:822-908](), [src/backend/opencl/CMakeLists.txt:631-663](), [CMakeModules/CPackConfig.cmake]()

## Runtime Dependency Requirements

For users of pre-built ArrayFire packages, the required runtime dependencies vary by backend:

### CPU Backend (afcpu)
- Either Intel MKL or FFTW+LAPACK+CBLAS
- Threading libraries

### CUDA Backend (afcuda)
- CUDA driver and runtime libraries
- CUDA numeric libraries (cuBLAS, cuFFT, cuSolver, cuSparse)
- Optionally cuDNN if built with it

### OpenCL Backend (afopencl)
- OpenCL runtime
- CPU math libraries
- OpenCL libraries (clFFT, CLBlast)

### Common Dependencies
- FreeImage (if built with imaging support)
- Forge (for visualization)

Sources: [src/backend/cuda/CMakeLists.txt:838-906](), [src/backend/opencl/CMakeLists.txt:631-663]()

## Internal Dependencies Management (Third-Party Libraries)

When external packages are not found and `AF_WITH_EXTERNAL_PACKAGES_ONLY` is not set, ArrayFire can download and build several dependencies:

| Library | Purpose | Managed By |
|---------|---------|------------|
| spdlog | Logging | FetchContent or find_package |
| fmt | String formatting | FetchContent or find_package |
| glad | OpenGL loading | FetchContent or find_package |
| span-lite | C++20 span | FetchContent or find_package |
| threads | Thread support | FetchContent or find_package |
| CUB | CUDA utilities | FetchContent (CUDA < 11) |
| googletest | Testing | FetchContent or find_package |
| clFFT | OpenCL FFT | Custom build |
| CLBlast | OpenCL BLAS | Custom build |

These are managed through CMake's FetchContent mechanism or custom build helpers.

Sources: [CMakeLists.txt:272-333](), [test/CMakeLists.txt:25-58](), [src/backend/opencl/CMakeLists.txt:11-13]()

## Cross-Platform Considerations

ArrayFire's dependency handling system accommodates different platforms:

### Windows
- Uses DLL versions of dependencies by default
- Special handling for CUDA paths and registry
- NSIS packaging for installers

### macOS
- Framework support
- Special handling for OpenCL headers
- Uses vecLib/Accelerate when available

### Linux
- Supports both .so and static libraries
- Integration with system package paths
- DEB/RPM packaging options

Sources: [CMakeLists.txt:31-37](), [CMakeModules/platform.cmake](), [CMakeModules/AFInstallDirs.cmake]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/details/algorithm.dox](docs/details/algorithm.dox)
- [docs/details/arith.dox](docs/details/arith.dox)
- [docs/details/blas.dox](docs/details/blas.dox)
- [docs/details/data.dox](docs/details/data.dox)
- [docs/details/random.dox](docs/details/random.dox)
- [include/af/algorithm.h](include/af/algorithm.h)
- [include/af/arith.h](include/af/arith.h)
- [include/af/blas.h](include/af/blas.h)
- [include/af/random.h](include/af/random.h)
- [src/api/c/binary.cpp](src/api/c/binary.cpp)
- [src/api/c/complex.cpp](src/api/c/complex.cpp)
- [src/api/c/implicit.cpp](src/api/c/implicit.cpp)
- [src/api/c/implicit.hpp](src/api/c/implicit.hpp)
- [src/api/c/norm.cpp](src/api/c/norm.cpp)
- [src/api/c/optypes.hpp](src/api/c/optypes.hpp)
- [src/api/c/unary.cpp](src/api/c/unary.cpp)
- [src/api/cpp/unary.cpp](src/api/cpp/unary.cpp)
- [src/backend/cpu/binary.hpp](src/backend/cpu/binary.hpp)
- [src/backend/cpu/unary.hpp](src/backend/cpu/unary.hpp)
- [src/backend/cuda/binary.hpp](src/backend/cuda/binary.hpp)
- [src/backend/cuda/kernel/jit.cuh](src/backend/cuda/kernel/jit.cuh)
- [src/backend/cuda/unary.hpp](src/backend/cuda/unary.hpp)
- [src/backend/opencl/binary.hpp](src/backend/opencl/binary.hpp)
- [src/backend/opencl/cast.hpp](src/backend/opencl/cast.hpp)
- [src/backend/opencl/kernel/jit.cl](src/backend/opencl/kernel/jit.cl)
- [src/backend/opencl/unary.hpp](src/backend/opencl/unary.hpp)
- [test/binary.cpp](test/binary.cpp)
- [test/math.cpp](test/math.cpp)
- [test/norm.cpp](test/norm.cpp)

</details>



The Core Components of ArrayFire provide the fundamental computational building blocks that power the library's high-performance tensor operations. This page gives an overview of the main functional components that form the backbone of ArrayFire's computational capabilities. For information about the underlying array system, memory management, and JIT compilation, see [Architecture](#2).

## Overview

ArrayFire's core components consist of several categories of operations that can be performed on arrays. These operations are implemented across different backends (CPU, CUDA, OpenCL, OneAPI) to enable seamless cross-platform acceleration.

```mermaid
flowchart TD
    User["User Application"] --> |Uses| API["ArrayFire API"]
    
    subgraph "Core Components"
        direction LR
        Arith["Arithmetic Operations"] --> |Uses| Array["Array System"]
        BLAS["BLAS Operations"] --> |Uses| Array
        Algo["Algorithm Operations"] --> |Uses| Array
        Random["Random Number Generation"] --> |Uses| Array
        Image["Image Processing"] --> |Uses| Array
        Graphics["Graphics System"] --> |Uses| Array
        
        Array --> JIT["JIT Compilation Engine"]
        JIT --> Backend["Backend System"]
    end
    
    API --> |Calls| Arith
    API --> |Calls| BLAS
    API --> |Calls| Algo
    API --> |Calls| Random
    API --> |Calls| Image
    API --> |Calls| Graphics
    
    Backend --> CPU["CPU Backend"]
    Backend --> CUDA["CUDA Backend"]
    Backend --> OpenCL["OpenCL Backend"]
    Backend --> OneAPI["OneAPI Backend"]
```

Sources: [include/af/arith.h:1-603](), [include/af/algorithm.h:1-317](), [include/af/blas.h:1-379](), [include/af/random.h:1-16]()

## Arithmetic Operations

Arithmetic operations form the foundation of ArrayFire's computational capabilities, ranging from basic arithmetic to advanced mathematical functions.

### Operation Categories

ArrayFire provides several categories of arithmetic operations:

| Category | Examples | Implementation |
|----------|----------|----------------|
| Basic Arithmetic | add, subtract, multiply, divide | Binary operations |
| Comparison | greater than, less than, equal to | Binary operations |
| Trigonometric | sin, cos, tan, asin, acos, atan | Unary operations |
| Exponential & Logarithmic | exp, log, pow | Unary/binary operations |
| Complex Number | complex, real, imag, conjg | Specialized functions |
| Rounding & Truncation | round, floor, ceil, trunc | Unary operations |
| Statistical | min, max | Binary operations |
| Logical | and, or, not | Binary/unary operations |
| Bitwise | bitand, bitor, bitnot | Binary/unary operations |

Sources: [include/af/arith.h:11-603](), [src/api/c/binary.cpp:1-179](), [src/api/c/unary.cpp:1-96]()

### Implementation Architecture

Arithmetic operations in ArrayFire follow a unified implementation pattern:

```mermaid
flowchart TD
    subgraph "Arithmetic Operation Flow"
        direction LR
        CPP["C++ API (af::add)"] --> C["C API (af_add)"]
        C --> Type["Type Determination"]
        Type --> Mode["Operation Mode Selection"]
        
        Mode --> |"Batch mode or same dims"| Regular["Regular Operation"]
        Mode --> |"Different dimensions"| Broadcast["Broadcast Operation"]
        Mode --> |"Sparse arrays"| Sparse["Sparse Operation"]
        
        Regular --> Backend["Backend Implementation"]
        Broadcast --> Backend
        Sparse --> Backend
        
        Backend --> JIT["JIT Compilation"]
        JIT --> Result["Result Array"]
    end
```

Sources: [src/api/c/binary.cpp:120-180](), [src/api/c/unary.cpp:52-64]()

### Operation Types

Arithmetic operations are broadly categorized into:

1. **Unary Operations**: Functions that take a single input array (e.g., `sin`, `exp`, `abs`)
   ```cpp
   // Generic unary operation pattern
   template<typename T, af_op_t op>
   Array<T> unaryOp(const Array<T> &in, dim4 outDim = dim4(-1, -1, -1, -1))
   ```

2. **Binary Operations**: Functions that take two input arrays (e.g., `add`, `mul`, `min`)
   ```cpp
   // Generic binary operation pattern
   template<typename T, af_op_t op>
   static inline af_array arithOp(const af_array lhs, const af_array rhs, const dim4 &odims)
   ```

Sources: [src/backend/cpu/unary.hpp:87-96](), [src/backend/cuda/unary.hpp:80-95](), [src/backend/opencl/unary.hpp:79-94](), [src/api/c/binary.cpp:52-66]()

## BLAS Operations

BLAS (Basic Linear Algebra Subprograms) operations provide efficient implementations of common linear algebra functions.

### Key BLAS Operations

| Operation | Description | API Functions |
|-----------|-------------|---------------|
| Matrix Multiplication | Multiplies two matrices | `matmul`, `matmulNT`, `matmulTN`, `matmulTT` |
| Dot Product | Computes the scalar dot product between vectors | `dot` |
| Matrix Transpose | Transposes a matrix | `transpose`, `transposeInPlace` |

Sources: [include/af/blas.h:18-192]()

### GEMM Implementation

The BLAS implementation supports the generalized matrix multiplication (GEMM) operation with full control over alpha and beta parameters:

```mermaid
flowchart LR
    A["Input Matrix A"] --> |"Optional transform\n(none/transpose/conjugate)"| TransA["Transformed A"]
    B["Input Matrix B"] --> |"Optional transform\n(none/transpose/conjugate)"| TransB["Transformed B"]
    TransA --> |"alpha * A"| AlphaA["Scaled A"]
    TransB --> |"B"| B2["B"]
    AlphaA --> |"*"| Multiply["Matrix Multiplication"]
    B2 --> |"*"| Multiply
    C["Input Matrix C"] --> |"beta * C"| BetaC["Scaled C"]
    Multiply --> |"+"| Add["Addition"]
    BetaC --> |"+"| Add
    Add --> Result["Result Matrix"]
```

Sources: [include/af/blas.h:202-268]()

### Batched Operations

ArrayFire BLAS operations support batched matrix multiplications, where multiple matrix multiplications are performed in parallel:

| Matrix A Size | Matrix B Size | Output Size | Description |
|---------------|---------------|-------------|-------------|
| (M, K, 1, 1) | (K, N, 1, 1) | (M, N, 1, 1) | Standard matrix multiplication |
| (M, K, b2, b3) | (K, N, b2, b3) | (M, N, b2, b3) | Batched multiplication with matching batch dimensions |
| (M, K, 1, 1) | (K, N, b2, b3) | (M, N, b2, b3) | Broadcasting A across batch dimensions |
| (M, K, b2, b3) | (K, N, 1, 1) | (M, N, b2, b3) | Broadcasting B across batch dimensions |

Sources: [include/af/blas.h:18-40](), [docs/details/blas.dox:17-26]()

## Algorithm Operations

Algorithm operations provide higher-level computational building blocks that operate on arrays, often involving reduction operations along specified dimensions.

### Reduction Operations

Reduction operations combine array elements along a specified dimension:

| Operation | Description | Function |
|-----------|-------------|----------|
| Sum | Sums array elements | `sum` |
| Product | Multiplies array elements | `product` |
| Minimum | Finds the minimum value | `min` |
| Maximum | Finds the maximum value | `max` |
| All True | Checks if all elements are true | `allTrue` |
| Any True | Checks if any elements are true | `anyTrue` |
| Count | Counts non-zero elements | `count` |

Sources: [include/af/algorithm.h:18-317](), [docs/details/algorithm.dox:13-133]()

### Key-Based Reductions

ArrayFire also supports reduction operations based on keys, where values are grouped by consecutive equal keys:

```mermaid
flowchart TD
    Keys["Input Keys:\n1, 1, 2, 2, 2, 3, 1, 1"]
    Values["Input Values:\n5, 6, 3, 4, 5, 8, 9, 2"]
    
    Keys --> Operation["sumByKey Operation"]
    Values --> Operation
    
    Operation --> OutKeys["Output Keys:\n1, 2, 3, 1"]
    Operation --> OutValues["Output Values:\n11, 12, 8, 11"]
    
    style Keys fill:#f9f9f9,stroke:#333
    style Values fill:#f9f9f9,stroke:#333
    style OutKeys fill:#f9f9f9,stroke:#333
    style OutValues fill:#f9f9f9,stroke:#333
```

Sources: [include/af/algorithm.h:59-78](), [docs/details/algorithm.dox:34-65]()

## Random Number Generation

ArrayFire provides comprehensive facilities for generating random numbers with various distributions.

### Random Engine

The random engine manages the state for random number generation:

```mermaid
flowchart TD
    Create["af::randomEngine()"] --> Engine["Random Engine"]
    Engine --> Seed["setSeed()"]
    Engine --> Type["setType()"]
    
    Engine --> |"Generate"| Uniform["randu()"]
    Engine --> |"Generate"| Normal["randn()"]
    
    Uniform --> Array1["Uniform Random Array"]
    Normal --> Array2["Normal Random Array"]
```

Sources: [include/af/random.h:1-16](), [docs/details/random.dox:1-18]()

## Integration with JIT System

A key aspect of ArrayFire's core components is their integration with the Just-In-Time (JIT) compilation system, which optimizes operations by fusing them into specialized kernels.

```mermaid
flowchart TD
    subgraph "JIT Compilation Flow"
        direction TB
        Op1["Array Operation 1\n(e.g., af::sin)"] --> JN1["JIT Node 1"]
        Op2["Array Operation 2\n(e.g., af::add)"] --> JN2["JIT Node 2"]
        Op3["Array Operation 3\n(e.g., af::exp)"] --> JN3["JIT Node 3"]
        
        JN1 --> AST["JIT Abstract Syntax Tree"]
        JN2 --> AST
        JN3 --> AST
        
        AST --> |"eval() called"| CodeGen["Code Generation"]
        CodeGen --> Backend["Backend-Specific Compilation"]
        Backend --> Execute["Execute Kernel"]
        Execute --> Result["Result Array"]
    end
```

The operation identifiers used in the JIT system are defined in `optypes.hpp`:

| Operation Type | Enumeration Value | Example Functions |
|----------------|-------------------|-------------------|
| Arithmetic | `af_add_t`, `af_sub_t`, etc. | `add`, `sub`, `mul`, `div` |
| Comparison | `af_lt_t`, `af_gt_t`, etc. | `lt`, `gt`, `le`, `ge` |
| Trigonometric | `af_sin_t`, `af_cos_t`, etc. | `sin`, `cos`, `tan` |
| Exponential | `af_exp_t`, `af_log_t`, etc. | `exp`, `log`, `pow` |

Sources: [src/api/c/optypes.hpp:12-102](), [src/backend/cuda/kernel/jit.cuh:29-48](), [src/backend/opencl/kernel/jit.cl:14-28]()

## Cross-Backend Implementation

Each core component is implemented across multiple backends, with specialized optimizations for each target platform.

```mermaid
flowchart LR
    subgraph "Core Operation Implementation"
        direction TB
        API["API Interface\n(e.g., af::add)"] --> CInterface["C Interface\n(e.g., af_add)"]
        CInterface --> BackendSelect["Backend Selection"]
        
        BackendSelect --> CPU["CPU Backend Implementation"]
        BackendSelect --> CUDA["CUDA Backend Implementation"]
        BackendSelect --> OpenCL["OpenCL Backend Implementation"]
        BackendSelect --> OneAPI["OneAPI Backend Implementation"]
        
        CPU --> CPUKernel["CPU Kernel"]
        CUDA --> CUDAKernel["CUDA Kernel"]
        OpenCL --> OpenCLKernel["OpenCL Kernel"]
        OneAPI --> OneAPIKernel["OneAPI Kernel"]
        
        CPUKernel --> Result["Result Array"]
        CUDAKernel --> Result
        OpenCLKernel --> Result
        OneAPIKernel --> Result
    end
```

Implementation across backends:

| Backend | Binary Operations | Unary Operations | JIT Support |
|---------|-----------------|-----------------|------------|
| CPU | `src/backend/cpu/binary.hpp` | `src/backend/cpu/unary.hpp` | Template-based |
| CUDA | `src/backend/cuda/binary.hpp` | `src/backend/cuda/unary.hpp` | NVRTC compilation |
| OpenCL | `src/backend/opencl/binary.hpp` | `src/backend/opencl/unary.hpp` | OpenCL runtime compilation |

Sources: [src/backend/cpu/unary.hpp:1-124](), [src/backend/cuda/unary.hpp:1-114](), [src/backend/opencl/unary.hpp:1-114](), [src/backend/cuda/binary.hpp:1-133](), [src/backend/opencl/binary.hpp:1-134](), [src/backend/cpu/binary.hpp:1-6039]()

## Testing Infrastructure

ArrayFire's core components are extensively tested to ensure correctness across different data types and operations:

```mermaid
flowchart TD
    Test["Test Framework"] --> |"Binary Operations"| BinaryTests["Binary Operation Tests"]
    Test --> |"Unary Operations"| UnaryTests["Unary Operation Tests"]
    Test --> |"Math Functions"| MathTests["Math Function Tests"]
    
    BinaryTests --> |"Generate Test Cases"| TestCases1["Test Cases\n(different types)"]
    UnaryTests --> |"Generate Test Cases"| TestCases2["Test Cases\n(different types)"]
    MathTests --> |"Generate Test Cases"| TestCases3["Test Cases\n(different types)"]
    
    TestCases1 --> Execute1["Execute Tests"]
    TestCases2 --> Execute2["Execute Tests"]
    TestCases3 --> Execute3["Execute Tests"]
    
    Execute1 --> Verify1["Verify Results"]
    Execute2 --> Verify2["Verify Results"]
    Execute3 --> Verify3["Verify Results"]
```

The testing framework uses macros to generate tests for different data types and operations:

| Test Macro | Purpose | Example |
|------------|---------|---------|
| `BINARY_TESTS_FLOAT` | Tests binary operations with float | `BINARY_TESTS_FLOAT(add)` |
| `BINARY_TESTS_DOUBLE` | Tests binary operations with double | `BINARY_TESTS_DOUBLE(sub)` |
| `UNARY_TEST` | Tests unary operations | `UNARY_TEST(float, sin)` |
| `MATH_TEST` | Tests math functions | `MATH_TEST(float, exp, 1e-5, 0.05f, 0.95f)` |

Sources: [test/binary.cpp:56-104](), [test/math.cpp:48-77]()

## Conclusion

ArrayFire's core components provide a comprehensive set of operations for tensor computation, designed for high performance across multiple hardware platforms. These components leverage the JIT compilation system and backend-specific optimizations to achieve efficient execution. The modular design allows for easy extension to new operations and backends while maintaining a consistent API.

---

# Page: Arithmetic Operations

# Arithmetic Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeModules/AFconfigure_deps_vars.cmake](CMakeModules/AFconfigure_deps_vars.cmake)
- [CMakeModules/InternalUtils.cmake](CMakeModules/InternalUtils.cmake)
- [CMakeModules/boost_package.cmake](CMakeModules/boost_package.cmake)
- [CMakeModules/compilers.h](CMakeModules/compilers.h)
- [docs/details/algorithm.dox](docs/details/algorithm.dox)
- [docs/details/arith.dox](docs/details/arith.dox)
- [docs/details/blas.dox](docs/details/blas.dox)
- [docs/details/data.dox](docs/details/data.dox)
- [docs/details/random.dox](docs/details/random.dox)
- [include/af/algorithm.h](include/af/algorithm.h)
- [include/af/arith.h](include/af/arith.h)
- [include/af/blas.h](include/af/blas.h)
- [include/af/random.h](include/af/random.h)
- [src/api/c/binary.cpp](src/api/c/binary.cpp)
- [src/api/c/complex.cpp](src/api/c/complex.cpp)
- [src/api/c/implicit.cpp](src/api/c/implicit.cpp)
- [src/api/c/implicit.hpp](src/api/c/implicit.hpp)
- [src/api/c/norm.cpp](src/api/c/norm.cpp)
- [src/api/c/optypes.hpp](src/api/c/optypes.hpp)
- [src/api/c/unary.cpp](src/api/c/unary.cpp)
- [src/api/cpp/unary.cpp](src/api/cpp/unary.cpp)
- [src/backend/common/complex.hpp](src/backend/common/complex.hpp)
- [src/backend/common/half.hpp](src/backend/common/half.hpp)
- [src/backend/common/unique_handle.hpp](src/backend/common/unique_handle.hpp)
- [src/backend/cpu/binary.hpp](src/backend/cpu/binary.hpp)
- [src/backend/cpu/kernel/ireduce.hpp](src/backend/cpu/kernel/ireduce.hpp)
- [src/backend/cpu/math.cpp](src/backend/cpu/math.cpp)
- [src/backend/cpu/math.hpp](src/backend/cpu/math.hpp)
- [src/backend/cpu/unary.hpp](src/backend/cpu/unary.hpp)
- [src/backend/cuda/binary.hpp](src/backend/cuda/binary.hpp)
- [src/backend/cuda/compile_module.cpp](src/backend/cuda/compile_module.cpp)
- [src/backend/cuda/kernel/jit.cuh](src/backend/cuda/kernel/jit.cuh)
- [src/backend/cuda/kernel/scan_by_key/CMakeLists.txt](src/backend/cuda/kernel/scan_by_key/CMakeLists.txt)
- [src/backend/cuda/kernel/thrust_sort_by_key/CMakeLists.txt](src/backend/cuda/kernel/thrust_sort_by_key/CMakeLists.txt)
- [src/backend/cuda/kernel/thrust_sort_by_key/thrust_sort_by_key_impl.cu](src/backend/cuda/kernel/thrust_sort_by_key/thrust_sort_by_key_impl.cu)
- [src/backend/cuda/math.hpp](src/backend/cuda/math.hpp)
- [src/backend/cuda/minmax_op.hpp](src/backend/cuda/minmax_op.hpp)
- [src/backend/cuda/unary.hpp](src/backend/cuda/unary.hpp)
- [src/backend/oneapi/math.cpp](src/backend/oneapi/math.cpp)
- [src/backend/oneapi/math.hpp](src/backend/oneapi/math.hpp)
- [src/backend/opencl/binary.hpp](src/backend/opencl/binary.hpp)
- [src/backend/opencl/cast.hpp](src/backend/opencl/cast.hpp)
- [src/backend/opencl/kernel/jit.cl](src/backend/opencl/kernel/jit.cl)
- [src/backend/opencl/kernel/names.hpp](src/backend/opencl/kernel/names.hpp)
- [src/backend/opencl/kernel/ops.cl](src/backend/opencl/kernel/ops.cl)
- [src/backend/opencl/math.cpp](src/backend/opencl/math.cpp)
- [src/backend/opencl/math.hpp](src/backend/opencl/math.hpp)
- [src/backend/opencl/unary.hpp](src/backend/opencl/unary.hpp)
- [test/binary.cpp](test/binary.cpp)
- [test/math.cpp](test/math.cpp)
- [test/norm.cpp](test/norm.cpp)

</details>



This page documents the arithmetic operations available in ArrayFire. Arithmetic operations form a core component of the ArrayFire library, enabling element-wise mathematical operations on arrays. For matrix multiplication and other linear algebra operations, see [BLAS Operations](#4.2).

## Overview

ArrayFire provides a comprehensive set of arithmetic operations that work on arrays of various dimensions and data types. These operations follow element-wise semantics and support broadcasting when array dimensions don't match exactly. The operations are optimized using Just-In-Time (JIT) compilation to maximize performance across different hardware backends.

```mermaid
flowchart TD
    subgraph "ArrayFire Arithmetic Operations"
        direction LR
        ArrayInput["af::array Input"] --> |"Element-wise operations"| ArithOps
        
        subgraph ArithOps["Arithmetic Operations"]
            BasicOps["Basic Arithmetic\n+, -, *, /"]
            ComparisonOps["Comparison\n<, >, ==, !="]
            MathFuncs["Math Functions\nsin, cos, exp, log"]
            ComplexOps["Complex Operations\nreal, imag, abs, arg"]
            BitwiseOps["Bitwise Operations\n&, |, ^, ~"]
            MinMaxOps["Min/Max, Clamp"]
        end
        
        ArithOps --> |"JIT Fusion"| JITTree["JIT Expression Tree"]
        JITTree --> |"Compile when evaluated"| Kernel["Optimized Kernel"]
        Kernel --> ArrayOutput["af::array Output"]
    end
```

Sources: [include/af/arith.h:1-603](), [src/api/c/unary.cpp:1-757](), [src/api/c/binary.cpp:1-379]()

## Implementation Architecture

Arithmetic operations in ArrayFire are implemented across a multi-layered architecture that abstracts the underlying hardware while maintaining high performance.

```mermaid
flowchart TD
    subgraph "User Interface"
        CPP["C++ API\naf::array + af::array"]
        C["C API\naf_add(...)"]
    end
    
    subgraph "Implementation Layers"
        Dispatch["Operation Dispatch\narithOp<T, op>()"]
        Backend["Backend Selection"]
        JIT["JIT Compilation System"]
    end
    
    subgraph "Backend-Specific Implementation"
        CUDA["CUDA Implementation\nsrc/backend/cuda/"]
        OpenCL["OpenCL Implementation\nsrc/backend/opencl/"]
        CPU["CPU Implementation\nsrc/backend/cpu/"]
        OneAPI["OneAPI Implementation\nsrc/backend/oneapi/"]
    end
    
    CPP --> Dispatch
    C --> Dispatch
    Dispatch --> Backend
    Backend --> JIT
    
    JIT --> CUDA
    JIT --> OpenCL
    JIT --> CPU
    JIT --> OneAPI
```

Sources: [src/api/c/binary.cpp:10-215](), [src/api/c/unary.cpp:10-96](), [src/backend/cuda/math.hpp:1-470](), [src/backend/opencl/math.hpp:1-152](), [src/backend/cpu/math.hpp:1-148](), [src/backend/oneapi/math.hpp:1-100]()

## Operation Categories

ArrayFire arithmetic operations are organized into several categories based on their functionality:

### Binary Operations

Binary operations take two arrays (or an array and a scalar) and produce a single output array:

| Operation | C++ Syntax | Description |
|-----------|------------|-------------|
| Addition | `a + b` or `af::add(a, b)` | Element-wise addition |
| Subtraction | `a - b` or `af::sub(a, b)` | Element-wise subtraction |
| Multiplication | `a * b` or `af::mul(a, b)` | Element-wise multiplication |
| Division | `a / b` or `af::div(a, b)` | Element-wise division |
| Minimum | `af::min(a, b)` | Element-wise minimum value |
| Maximum | `af::max(a, b)` | Element-wise maximum value |
| Modulo | `af::mod(a, b)` | Remainder after division |
| Power | `af::pow(a, b)` | Element-wise exponentiation |
| Hypot | `af::hypot(a, b)` | Hypotenuse of input arrays (√(a² + b²)) |

Sources: [include/af/arith.h:15-220](), [src/api/c/binary.cpp:52-108]()

### Unary Operations

Unary operations take a single array input and apply a function to each element:

| Category | Operations |
|----------|------------|
| Trigonometric | `sin`, `cos`, `tan`, `asin`, `acos`, `atan` |
| Hyperbolic | `sinh`, `cosh`, `tanh`, `asinh`, `acosh`, `atanh` |
| Exponential | `exp`, `expm1`, `log`, `log10`, `log2`, `log1p`, `sqrt`, `cbrt`, `pow2` |
| Rounding | `floor`, `ceil`, `round`, `trunc` |
| Statistical | `erf`, `erfc`, `lgamma`, `tgamma` |
| Special | `factorial`, `sigmoid`, `abs`, `sign` |

Sources: [include/af/arith.h:220-578](), [src/api/c/unary.cpp:52-174]()

### Complex Number Operations

ArrayFire provides specialized functions for working with complex numbers:

| Operation | Description |
|-----------|-------------|
| `complex` | Create complex array from real and/or imaginary parts |
| `real` | Extract real part of complex array |
| `imag` | Extract imaginary part of complex array |
| `abs` | Calculate absolute value/magnitude |
| `arg` | Calculate phase angle (in radians) |
| `conjg` | Calculate complex conjugate |

Sources: [include/af/arith.h:332-392](), [src/api/c/complex.cpp:1-200]()

### Bitwise Operations

Bitwise operations work on integer arrays:

| Operation | C++ Syntax | Description |
|-----------|------------|-------------|
| Bitwise AND | `af::bitand(a, b)` | Perform bitwise AND |
| Bitwise OR | `af::bitor(a, b)` | Perform bitwise OR |
| Bitwise XOR | `af::bitxor(a, b)` | Perform bitwise XOR |
| Bitwise NOT | `af::bitnot(a)` | Invert all bits |
| Left Shift | `af::bitshiftl(a, b)` | Shift bits left |
| Right Shift | `af::bitshiftr(a, b)` | Shift bits right |

Sources: [include/af/arith.h:767-895](), [src/api/c/unary.cpp:582-616]()

### Comparison Operations

Comparison operations produce boolean arrays:

| Operation | C++ Syntax | Description |
|-----------|------------|-------------|
| Equal | `a == b` or `af::eq(a, b)` | Elements are equal |
| Not Equal | `a != b` or `af::neq(a, b)` | Elements are not equal |
| Greater Than | `a > b` or `af::gt(a, b)` | Left element is greater |
| Greater Than or Equal | `a >= b` or `af::ge(a, b)` | Left element is greater or equal |
| Less Than | `a < b` or `af::lt(a, b)` | Left element is less |
| Less Than or Equal | `a <= b` or `af::le(a, b)` | Left element is less or equal |

Sources: [include/af/arith.h:667-766]()

## Type Support and Promotion

ArrayFire supports a wide range of data types for arithmetic operations and follows type promotion rules when different types are involved:

```mermaid
flowchart LR
    subgraph "Data Types"
        direction TB
        Integer["Integer Types\nb8, s8, u8, s16, u16, s32, u32, s64, u64"]
        Float["Floating Point Types\nf16, f32, f64"]
        Complex["Complex Types\nc32, c64"]
    end
    
    subgraph "Type Promotion"
        direction TB
        Rule1["Integer + Integer → Integer"]
        Rule2["Integer + Float → Float"]
        Rule3["Float + Float → Higher Precision Float"]
        Rule4["Any + Complex → Complex"]
    end
    
    Integer --> Rule1
    Integer --> Rule2
    Float --> Rule2
    Float --> Rule3
    Integer --> Rule4
    Float --> Rule4
    Complex --> Rule4
```

Sources: [src/api/c/binary.cpp:125-173](), [include/af/arith.h:908-926]()

## Broadcasting Rules

ArrayFire supports broadcasting, which allows operations between arrays of different shapes:

1. If dimensions match exactly, operations are performed element-wise
2. If dimensions don't match but are compatible, the smaller array is broadcasted to match the larger one
3. When one dimension is 1 and the other is greater than 1, the dimension of 1 is repeated

```mermaid
flowchart TD
    subgraph "Broadcasting Examples"
        direction LR
        Ex1["[3,3] + [3,3] → [3,3]"]
        Ex2["[3,3] + [3,1] → [3,3]"]
        Ex3["[3,1] + [1,3] → [3,3]"]
        Ex4["[3,3] + [scalar] → [3,3]"]
    end
    
    subgraph "Implementation"
        direction LR
        Check["Check dimension compatibility"]
        Tile["Tile smaller arrays as needed"]
        Execute["Execute operation"]
    end
    
    Ex1 --> Check
    Ex2 --> Check
    Ex3 --> Check
    Ex4 --> Check
    Check --> Tile
    Tile --> Execute
```

Sources: [src/api/c/binary.cpp:69-96]()

## JIT Compilation System

ArrayFire uses Just-In-Time (JIT) compilation to optimize arithmetic operations:

```mermaid
flowchart TD
    subgraph "JIT Optimization Process"
        direction LR
        Op1["a + b"] --> JITTree["JIT Expression Tree"]
        Op2["sin(c)"] --> JITTree
        JITTree --> Fusion["Operation Fusion"]
        Fusion --> CodeGen["Kernel Code Generation"]
        CodeGen --> Compile["Backend-specific Compilation"]
        Compile --> Cache["Kernel Cache"]
        Cache --> Execute["Execute Kernel"]
    end
    
    subgraph "Benefits"
        direction TB
        Benefit1["Eliminate Temporary Arrays"]
        Benefit2["Reduce Memory Transfers"]
        Benefit3["Exploit Operation Parallelism"]
    end
    
    Execute --> Benefit1
    Execute --> Benefit2
    Execute --> Benefit3
```

Sources: [src/backend/cuda/compile_module.cpp:32-95](), [src/backend/opencl/kernel/jit.cl:10-250](), [src/backend/cuda/kernel/jit.cuh:1-200]()

## C++ vs C API Examples

The majority of users will use the C++ API, but ArrayFire also provides a C API for compatibility:

### C++ API Example

```cpp
// C++ API
af::array a = af::randu(5, 5);
af::array b = af::randu(5, 5);

// Basic arithmetic operations
af::array sum = a + b;               // Addition
af::array diff = a - b;              // Subtraction
af::array product = a * b;           // Multiplication
af::array quotient = a / b;          // Division

// Mathematical functions
af::array sinvals = af::sin(a);      // Sine function
af::array logvals = af::log(a);      // Natural logarithm
af::array powvals = af::pow(a, 2.5); // Power function
```

### C API Example

```c
// C API
af_array a, b, result;
af_randu(&a, 5, 5, f32, afDevice);
af_randu(&b, 5, 5, f32, afDevice);

// Basic arithmetic operations
af_add(&result, a, b, false);        // Addition
af_sub(&result, a, b, false);        // Subtraction
af_mul(&result, a, b, false);        // Multiplication
af_div(&result, a, b, false);        // Division

// Mathematical functions
af_sin(&result, a);                  // Sine function
af_log(&result, a);                  // Natural logarithm
af_pow(&result, a, b, false);        // Power function
```

Sources: [include/af/arith.h:12-604](), [include/af/arith.h:606-1180]()

## Implementation Details

### Backend-Specific Optimizations

Each backend implements arithmetic operations differently to take advantage of hardware-specific features:

| Backend | Key Optimizations |
|---------|------------------|
| CPU | Multi-threading, SIMD instructions, MKL/FFTW acceleration |
| CUDA | GPU parallelism, cuBLAS, fast math options |
| OpenCL | Cross-platform GPU acceleration, kernel fusion |
| OneAPI | SYCL-based acceleration for Intel hardware |

Sources: [src/backend/cuda/math.hpp:37-110](), [src/backend/opencl/math.hpp:36-110](), [src/backend/cpu/math.hpp:24-70](), [src/backend/oneapi/math.hpp:30-70]()

### Fast Math Options

ArrayFire provides a fast math option that can be enabled for increased performance at the cost of some precision:

```mermaid
flowchart LR
    subgraph "Fast Math Effects"
        direction TB
        Speed["Increased Performance"]
        Precision["Reduced Precision\nfor some operations"]
    end
    
    subgraph "Configuration"
        direction TB
        CMake["CMake option\nAF_WITH_FAST_MATH"]
        Runtime["Runtime configuration"]
    end
    
    CMake --> FastMath["Fast Math Enabled?"]
    Runtime --> FastMath
    
    FastMath -->|Yes| Speed
    FastMath -->|Yes| Precision
```

Sources: [src/backend/cuda/math.hpp:37-41](), [src/backend/opencl/math.hpp:111-115](), [CMakeModules/InternalUtils.cmake:100-130]()

## Performance Considerations

When working with arithmetic operations in ArrayFire, consider the following to maximize performance:

1. **Minimize separate operations**: Combine multiple operations when possible to allow JIT fusion.
2. **Use appropriate data types**: Higher precision types (double vs float) can significantly impact performance.
3. **Consider memory layout**: Column-major operations may perform better than row-major operations.
4. **Use scalar operations efficiently**: Operations with scalars are optimized differently than array-array operations.
5. **Batch operations when possible**: Operating on larger arrays at once is more efficient than many small operations.

Sources: [test/binary.cpp:181-265](), [src/api/c/binary.cpp:100-180]()

## Testing and Verification

ArrayFire includes extensive tests for arithmetic operations to ensure correctness across different data types, sizes, and edge cases:

1. Basic binary operation tests (addition, subtraction, etc.) across all data types
2. Tests for mixed-type operations (float + double, complex + real, etc.)
3. Broadcasting tests
4. Edge case tests (NaN, Inf, large values, etc.)
5. Precision tests, especially for transcendental functions

Sources: [test/binary.cpp:1-566](), [test/math.cpp:1-200]()

---

# Page: BLAS Operations

# BLAS Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/details/algorithm.dox](docs/details/algorithm.dox)
- [docs/details/arith.dox](docs/details/arith.dox)
- [docs/details/blas.dox](docs/details/blas.dox)
- [docs/details/data.dox](docs/details/data.dox)
- [docs/details/random.dox](docs/details/random.dox)
- [include/af/algorithm.h](include/af/algorithm.h)
- [include/af/arith.h](include/af/arith.h)
- [include/af/blas.h](include/af/blas.h)
- [include/af/random.h](include/af/random.h)

</details>



This document describes the BLAS (Basic Linear Algebra Subprograms) operations available in ArrayFire. These operations provide efficient implementations of fundamental linear algebra routines that leverage optimized backend libraries. For more general arithmetic operations, see [Arithmetic Operations](#4.1).

## Overview of BLAS Support

ArrayFire provides a high-level interface to BLAS operations across all supported backends (CPU, CUDA, OpenCL, and OneAPI). These operations are optimized to use hardware-specific libraries when available, such as:

- **CPU Backend**: Intel MKL, CBLAS, LAPACK
- **CUDA Backend**: cuBLAS, cuSolver
- **OpenCL Backend**: clBLAS, CLBlast
- **OneAPI Backend**: oneMKL

The primary BLAS operations in ArrayFire include:

- Matrix multiplication
- Dot product
- Matrix transposition

Sources: [include/af/blas.h:10-46](), [docs/details/blas.dox:1-15]()

## Architecture

BLAS operations in ArrayFire follow the same architecture as other operations, allowing them to be automatically dispatched to the appropriate backend while providing a unified API.

**BLAS Operations Architecture**

```mermaid
flowchart TD
    subgraph "User API"
        AF_API["af::matmul / af::dot / af::transpose"]
        C_API["af_matmul / af_dot / af_transpose / af_gemm"]
    end

    subgraph "Backend Selection"
        Unified["Backend Manager"]
    end

    subgraph "Backends"
        CPU["CPU BLAS Implementation"]
        CUDA["CUDA BLAS Implementation"]
        OpenCL["OpenCL BLAS Implementation"]
        OneAPI["OneAPI BLAS Implementation"]
    end

    subgraph "Hardware Libraries"
        CPU_Libs["MKL / LAPACK / CBLAS"]
        CUDA_Libs["cuBLAS / cuSolver"]
        OpenCL_Libs["clBLAS / CLBlast"]
        OneAPI_Libs["oneMKL"]
    end

    AF_API --> Unified
    C_API --> Unified
    Unified --> CPU
    Unified --> CUDA
    Unified --> OpenCL
    Unified --> OneAPI
    
    CPU --> CPU_Libs
    CUDA --> CUDA_Libs
    OpenCL --> OpenCL_Libs
    OneAPI --> OneAPI_Libs
```

Sources: [include/af/blas.h:13-194]()

## Matrix Multiplication

Matrix multiplication is one of the most important and frequently used BLAS operations. ArrayFire provides several variants of matrix multiplication functions.

### Basic Matrix Multiplication

The primary matrix multiplication function is `matmul`, which computes the product of two arrays.

```mermaid
flowchart LR
    A["Array A (M×K)"] --> matmul
    B["Array B (K×N)"] --> matmul
    matmul["af::matmul / af_matmul"] --> C["Result C (M×N)"]
    optA["Optional: AF_MAT_NONE\nAF_MAT_TRANS\nAF_MAT_CTRANS"] --> matmul
    optB["Optional: AF_MAT_NONE\nAF_MAT_TRANS\nAF_MAT_CTRANS"] --> matmul
```

Sources: [include/af/blas.h:16-46](), [include/af/blas.h:270-296]()

### Convenience Functions

For common matrix multiplication patterns, ArrayFire provides convenience functions:

- `matmulNT`: Multiplies the first matrix with the transpose of the second matrix
- `matmulTN`: Multiplies the transpose of the first matrix with the second matrix
- `matmulTT`: Multiplies the transpose of the first matrix with the transpose of the second matrix

These are shorthand for specific combinations of options to the main `matmul` function.

Sources: [include/af/blas.h:48-94]()

### Chained Matrix Multiplication

ArrayFire optimizes matrix chain multiplication to minimize temporary allocations:

- `matmul(a, b, c)`: Computes a × b × c efficiently
- `matmul(a, b, c, d)`: Computes a × b × c × d efficiently

Sources: [include/af/blas.h:96-128]()

### GEMM Interface

The C API provides a more explicit General Matrix Multiplication (GEMM) interface through `af_gemm` that follows the standard BLAS GEMM definition:

```
C = alpha * op(A) * op(B) + beta * C
```

Where:
- `op(X)` is either X or X^T (transpose of X), depending on the options
- `alpha` and `beta` are scalar values
- A, B, and C are matrices

This interface gives more control over the multiplication operation and allows reusing existing memory for the output.

Sources: [include/af/blas.h:201-267]()

### Batched Matrix Multiplication

ArrayFire supports batched matrix multiplication for efficiently computing multiple matrix products simultaneously. The following batching configurations are supported:

| Matrix A Size | Matrix B Size | Output Matrix Size |
|---------------|---------------|-------------------|
| (M, K, 1, 1)  | (K, N, 1, 1)  | (M, N, 1, 1)      |
| (M, K, b2, b3)| (K, N, b2, b3)| (M, N, b2, b3)    |
| (M, K, 1, 1)  | (K, N, b2, b3)| (M, N, b2, b3)    |
| (M, K, b2, b3)| (K, N, 1, 1)  | (M, N, b2, b3)    |

When one matrix is 2D and the other is multi-dimensional, the 2D matrix is automatically broadcasted without additional memory allocations.

Sources: [docs/details/blas.dox:8-30]()

### Sparse Matrix Support

ArrayFire supports sparse-dense matrix multiplication with some constraints:
- The sparse matrix must be the left-hand side operand
- Only CSR (Compressed Sparse Row) format is supported
- Only `AF_MAT_NONE`, `AF_MAT_TRANS`, and `AF_MAT_CTRANS` options are supported for the sparse matrix
- Only `AF_MAT_NONE` option is supported for the dense matrix
- The output is always a dense matrix

Sources: [include/af/blas.h:27-34](), [include/af/blas.h:275-282]()

## Dot Product

The dot product (or inner product) calculates the sum of the element-wise products of two arrays.

```mermaid
flowchart LR
    A["Array A"] --> dot
    B["Array B"] --> dot
    optA["Optional: AF_MAT_NONE\nAF_MAT_CONJ"] --> dot
    optB["Optional: AF_MAT_NONE\nAF_MAT_CONJ"] --> dot
    dot["af::dot / af_dot"] --> result["Scalar Result"]
```

ArrayFire provides two ways to compute dot products:

1. **Array return**: Returns the result as a single-element array
   - `array dot(const array &lhs, const array &rhs, const matProp optLhs, const matProp optRhs)`

2. **Template return**: Returns the result as a scalar value directly to the host
   - `template<typename T> T dot(const array &lhs, const array &rhs, const matProp optLhs, const matProp optRhs)`

The C API also provides `af_dot_all` which returns the result directly to the host as separate real and imaginary components.

Sources: [include/af/blas.h:130-172](), [include/af/blas.h:298-348]()

## Matrix Transposition

ArrayFire provides functions to transpose matrices, with options for complex conjugate transposition.

```mermaid
flowchart LR
    A["Array A (M×N)"] --> transpose
    conjugate["Optional: conjugate=true/false"] --> transpose
    transpose["af::transpose / af_transpose"] --> B["Array B (N×M)"]
```

There are two transpose variants:

1. **Standard transpose**: Creates a new array containing the transposed data
   - `array transpose(const array &in, const bool conjugate)`

2. **In-place transpose**: Performs the transposition in the same memory, modifying the input array
   - `void transposeInPlace(array &in, const bool conjugate)`

For matrices with more than two dimensions, the first two dimensions are transposed while higher dimensions remain unchanged.

Sources: [include/af/blas.h:174-193](), [include/af/blas.h:351-374](), [docs/details/blas.dox:54-77]()

## Performance Considerations

BLAS operations in ArrayFire are heavily optimized. Here are some performance considerations:

1. **Backend Selection**: BLAS performance can vary significantly between backends. The CUDA backend typically provides the best performance for large matrices on systems with NVIDIA GPUs.

2. **Memory Layout**: ArrayFire uses column-major memory layout (like Fortran), which aligns with most BLAS libraries. This improves performance by avoiding unnecessary transpositions.

3. **Data Types**: Different data types may have different performance characteristics:
   - `f32` (single precision) is typically fastest
   - `f64` (double precision) may be significantly slower, especially on consumer GPUs
   - `s8` (8-bit integer) has limited support in the CUDA backend with specific requirements

4. **Batching**: Use batched operations where possible instead of loops for better performance.

5. **In-place Operations**: Use in-place transposition when possible to avoid memory allocations.

```mermaid
flowchart TD
    User["User Code"] -->|"af::matmul(A, B)"|  AF_API

    subgraph "ArrayFire Execution"
        AF_API["BLAS API Call"] --> Backend["Backend Selection"]
        Backend --> CPU_Path["CPU Path"]
        Backend --> CUDA_Path["CUDA Path"]
        Backend --> OCL_Path["OpenCL Path"]
        Backend --> OneAPI_Path["OneAPI Path"]
        
        CPU_Path --> MKL["Intel MKL / CBLAS"]
        CUDA_Path --> cuBLAS["NVIDIA cuBLAS"]
        OCL_Path --> clBLAS["clBLAS / CLBlast"]
        OneAPI_Path --> oneMKL["oneMKL"]
        
        MKL --> Result["Return Result"]
        cuBLAS --> Result
        clBLAS --> Result
        oneMKL --> Result
    end
    
    Result --> User
```

Sources: [include/af/blas.h:200-267](), [docs/details/blas.dox:1-82]()

## BLAS and JIT Compilation

ArrayFire uses a Just-In-Time (JIT) compilation system for many operations, but core BLAS operations typically bypass the JIT system and directly call optimized library functions from the backend-specific libraries. This approach provides maximum performance for these critical operations.

Sources: [docs/details/blas.dox:1-82]()

---

# Page: Algorithm Operations

# Algorithm Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/details/algorithm.dox](docs/details/algorithm.dox)
- [docs/details/arith.dox](docs/details/arith.dox)
- [docs/details/blas.dox](docs/details/blas.dox)
- [docs/details/data.dox](docs/details/data.dox)
- [docs/details/random.dox](docs/details/random.dox)
- [include/af/algorithm.h](include/af/algorithm.h)
- [include/af/arith.h](include/af/arith.h)
- [include/af/blas.h](include/af/blas.h)
- [include/af/compatible.h](include/af/compatible.h)
- [include/af/random.h](include/af/random.h)
- [src/api/c/gaussian_kernel.cpp](src/api/c/gaussian_kernel.cpp)
- [src/api/c/reduce.cpp](src/api/c/reduce.cpp)
- [src/api/cpp/gaussian_kernel.cpp](src/api/cpp/gaussian_kernel.cpp)
- [src/api/cpp/reduce.cpp](src/api/cpp/reduce.cpp)
- [src/backend/cpu/ireduce.cpp](src/backend/cpu/ireduce.cpp)
- [src/backend/cpu/ireduce.hpp](src/backend/cpu/ireduce.hpp)
- [src/backend/cuda/ireduce.cpp](src/backend/cuda/ireduce.cpp)
- [src/backend/cuda/ireduce.hpp](src/backend/cuda/ireduce.hpp)
- [src/backend/cuda/kernel/ireduce.cuh](src/backend/cuda/kernel/ireduce.cuh)
- [src/backend/opencl/ireduce.cpp](src/backend/opencl/ireduce.cpp)
- [src/backend/opencl/ireduce.hpp](src/backend/opencl/ireduce.hpp)
- [src/backend/opencl/kernel/iops.cl](src/backend/opencl/kernel/iops.cl)
- [src/backend/opencl/kernel/ireduce_dim.cl](src/backend/opencl/kernel/ireduce_dim.cl)
- [src/backend/opencl/kernel/ireduce_first.cl](src/backend/opencl/kernel/ireduce_first.cl)
- [test/imageio.cpp](test/imageio.cpp)
- [test/reduce.cpp](test/reduce.cpp)
- [test/testHelpers.hpp](test/testHelpers.hpp)

</details>



Algorithm Operations in ArrayFire cover a set of functions that perform data transformation and reduction across array elements. This page details the reduction, scan, and key-based algorithmic operations available in the library. For matrix operations and linear algebra functions, see [BLAS Operations](#4.2).

## Overview

ArrayFire provides several categories of algorithm operations:

1. **Reduction Operations** - Functions that reduce arrays along a dimension (sum, product, min, max, etc.)
2. **Reduction by Key Operations** - Functions that perform reductions based on key groupings
3. **Scan Operations** - Cumulative operations like prefix sums (inclusive scan)
4. **Index-based Reductions** - Functions that return both the reduced values and their indices

These operations are highly optimized across all backends (CPU, CUDA, OpenCL, and OneAPI) and form a foundation for many common data processing tasks.

## Reduction Operations

Reduction operations combine all elements along a specified dimension of an array into a single value per slice, resulting in an array with one fewer dimension.

### Basic Reduction Functions

| Function | Description | Return Type |
|----------|-------------|-------------|
| `sum` | Sum elements along a dimension | Same as input or promoted type |
| `product` | Multiply elements along a dimension | Same as input or promoted type |
| `min` | Find minimum values along a dimension | Same as input |
| `max` | Find maximum values along a dimension | Same as input |
| `allTrue` | Check if all elements are true along a dimension | b8 (boolean) |
| `anyTrue` | Check if any elements are true along a dimension | b8 (boolean) |
| `count` | Count non-zero elements along a dimension | u32 (unsigned int) |

### Type Promotion

For some operations like `sum` and `product`, input types may be promoted to prevent overflow:

| Input Type | Output Type |
|------------|-------------|
| f32, f64, c32, c64 | Same as input |
| s32, s64, u32, u64 | Same as input |
| s16, s8 | s32 |
| u16, u8, b8 | u32 |
| f16 (half) | f32 (for `sum` and `product`) |

### Usage Examples

Basic reductions along a dimension:

```cpp
array a = randu(5, 3);           // 5x3 random array
array row_sum = sum(a, 0);       // Sum along first dimension (rows)
array col_sum = sum(a, 1);       // Sum along second dimension (columns)
```

Scalar reductions across all dimensions:

```cpp
float total = sum<float>(a);     // Sum all elements, return scalar
bool any_zeros = anyTrue<bool>(a < 0.1); // Check if any values are < 0.1
```

Sources: [include/af/algorithm.h:17-29](include/af/algorithm.h:17-29), [include/af/algorithm.h:80-91](include/af/algorithm.h:80-91), [src/api/cpp/reduce.cpp:17-27](src/api/cpp/reduce.cpp:17-27)

### Reduction Flow

When you call a reduction function, ArrayFire processes the operation through several layers:

```mermaid
flowchart TD
    A["User Code\naf::sum(array, dim)"] --> B["C++ API\naf::sum()"]
    B --> C["C API\naf_sum()"]
    C --> D["Backend Selection\nreduce<af_sum_t, T, To>()"]
    D --> E1["CPU Backend\nKernel"]
    D --> E2["CUDA Backend\nKernel"]
    D --> E3["OpenCL Backend\nKernel"]
    D --> E4["OneAPI Backend\nKernel"]
    E1 --> F["Reduced Array Result"]
    E2 --> F
    E3 --> F
    E4 --> F
```

Sources: [src/api/c/reduce.cpp:39-44](src/api/c/reduce.cpp:39-44), [src/api/cpp/reduce.cpp:17-27](src/api/cpp/reduce.cpp:17-27)

## Reduction by Key Operations

Reduction by key operations perform reductions on groups of elements that share the same consecutive key values. These functions take two inputs:

1. A keys array that defines the grouping
2. A values array to be reduced

Elements in the values array that correspond to the same consecutive key are reduced together.

### Available Reduction by Key Functions

| Function | Description |
|----------|-------------|
| `sumByKey` | Sum elements with the same key |
| `productByKey` | Multiply elements with the same key |
| `minByKey` | Find minimum value within each key group |
| `maxByKey` | Find maximum value within each key group |
| `allTrueByKey` | Check if all elements with the same key are true |
| `anyTrueByKey` | Check if any elements with the same key are true |
| `countByKey` | Count non-zero elements with the same key |

### How Reduction by Key Works

```mermaid
flowchart TD
    A["Keys Array\n[0, 2, 2, 9, 5, 5, 5, 8]"] --> C["Group by\nConsecutive Keys"]
    B["Values Array\n[0, 7, 1, 6, 2, 5, 3, 4]"] --> C
    C --> D["Apply Reduction\nOperation"]
    D --> E["Output Keys\n[0, 2, 9, 5, 8]"]
    D --> F["Output Values\n[0, 8, 6, 10, 4]"]
```

### Example Usage

```cpp
// Keys array with repeated values
array keys = array({0, 2, 2, 9, 5, 5, 5, 8});

// Values to be reduced
array vals = array({0, 7, 1, 6, 2, 5, 3, 4});

// Result arrays
array reduced_keys, reduced_vals;

// Sum values grouped by consecutive equal keys
sumByKey(reduced_keys, reduced_vals, keys, vals);

// reduced_keys = [0, 2, 9, 5, 8]
// reduced_vals = [0, 8, 6, 10, 4]
```

Notes:
- Keys must be integer type (s32 or u32)
- Only consecutive key values are grouped together
- If a key repeats later in the array, it's treated as a separate group
- Multi-dimensional arrays are supported

Sources: [include/af/algorithm.h:59-78](include/af/algorithm.h:59-78), [src/api/cpp/reduce.cpp:29-45](src/api/cpp/reduce.cpp:29-45), [test/reduce.cpp:353-384](test/reduce.cpp:353-384)

## Scan Operations

Scan operations (also known as prefix operations) compute cumulative results along a specified dimension. ArrayFire provides the `accum` function, which performs an inclusive scan.

### Inclusive Scan with `accum`

For a 1D array X, the inclusive cumulative sum calculates x_i = sum(x_0, x_1, ..., x_i) for every element x_i in X.

```mermaid
flowchart LR
    A["Input Array\n[1, 2, 3, 4, 5]"] --> B["accum(input, 0)"]
    B --> C["Output Array\n[1, 3, 6, 10, 15]"]
    D["Scan Direction\n(dimension=0)"] --> B
```

### Example Usage

```cpp
// Create a 1D array
array a = array({1, 2, 3, 4, 5});

// Compute cumulative sum
array result = accum(a);  // [1, 3, 6, 10, 15]

// For 2D arrays, specify dimension
array b = array({{1, 2, 3}, {4, 5, 6}});
array col_scan = accum(b, 0);  // Scan along columns
array row_scan = accum(b, 1);  // Scan along rows
```

Sources: [include/af/algorithm.h:533-534](include/af/algorithm.h:533-534), [docs/details/algorithm.dox:315-329](docs/details/algorithm.dox:315-329)

## Index-based Reduction Operations

ArrayFire provides reduction functions that return both the result values and the indices where those values were found.

### Available Index-based Functions

| Function | Returns |
|----------|---------|
| `min(val, idx, array, dim)` | Minimum values and their indices along a dimension |
| `max(val, idx, array, dim)` | Maximum values and their indices along a dimension |
| `min(val, idx, array)` | Minimum value and its index across all elements |
| `max(val, idx, array)` | Maximum value and its index across all elements |

### Example Usage

```cpp
// Find minimum and its location in each column
array values, indices;
array a = randu(5, 3);
min(values, indices, a, 0);  // Dimension 0 (along rows)

// Find global maximum value and its linear index
float max_val;
unsigned max_idx;
max(&max_val, &max_idx, a);
```

### Implementation Flow

```mermaid
flowchart TD
    A["User Code\nmin(val, idx, array, dim)"] --> B["C++ API\nvoid min(array&, array&, array, int)"]
    B --> C["C API\naf_imin(&out, &loc, array, dim)"]
    C --> D["Backend Selection\nireduce<af_min_t, T>(array, dim)"]
    D --> E1["CPU\nireduce_dim<af_min_t, T>"]
    D --> E2["CUDA\nireduce<T, af_min_t>"]
    D --> E3["OpenCL\nireduce<T, af_min_t>"]
    E1 --> F["val = Minimum Values\nidx = Indices"]
    E2 --> F
    E3 --> F
```

Sources: [include/af/algorithm.h:459-489](include/af/algorithm.h:459-489), [src/api/cpp/reduce.cpp:166-179](src/api/cpp/reduce.cpp:166-179), [src/backend/cpu/ireduce.cpp:13-57](src/backend/cpu/ireduce.cpp:13-57)

## Best Practices

1. **Select the Right Dimension**: When using reduction operations, remember that dimension 0 refers to rows, dimension 1 to columns, etc.

2. **Type Awareness**: Be aware of type promotions to prevent overflow in reductions of integer types.

3. **Performance Considerations**:
   - Reductions along the first dimension (0) are typically faster due to memory layout
   - Scan operations are optimized for contiguous memory access

4. **NaN Handling**: Many reduction functions offer variants with a `nanval` parameter that replaces NaN values before reduction:
   ```cpp
   // Replace NaN values with 0 during summation
   array result = sum(input, dim, 0.0);
   ```

5. **Ragged Reductions**: For operations on variable-length data, use the ragged variants:
   ```cpp
   // Ragged maximum along dimension
   array ragged_len = array({3, 5, 2}); // Length of each segment
   array max_vals, max_idxs;
   max(max_vals, max_idxs, input, ragged_len, dim);
   ```

Sources: [include/af/algorithm.h:31-43](include/af/algorithm.h:31-43), [test/reduce.cpp:269-299](test/reduce.cpp:269-299)

## Common Error Cases

1. **Dimension Out of Bounds**: Attempting to reduce along a dimension larger than the array's dimensionality. ArrayFire will silently return the input array.

2. **Key Type Error**: Reduction by key operations require integer key arrays (s32 or u32).

3. **Dimension Size Mismatch**: For reduction by key, the keys array must have the same number of elements as the dimension being reduced in the values array.

This documentation covers the primary algorithm operations in ArrayFire that transform data through reduction, scan, and related techniques. These operations form the building blocks for many computational tasks in scientific computing, data analysis, and machine learning.

---

# Page: Image Processing

# Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CITATION.md](.github/CITATION.md)
- [docs/details/image.dox](docs/details/image.dox)
- [examples/image_processing/confidence_connected_components.cpp](examples/image_processing/confidence_connected_components.cpp)
- [include/af/defines.h](include/af/defines.h)
- [include/af/image.h](include/af/image.h)
- [include/af/macros.h](include/af/macros.h)
- [include/af/traits.hpp](include/af/traits.hpp)
- [include/arrayfire.h](include/arrayfire.h)
- [src/api/c/error.cpp](src/api/c/error.cpp)
- [src/api/c/imageio.cpp](src/api/c/imageio.cpp)
- [src/api/c/imageio2.cpp](src/api/c/imageio2.cpp)
- [src/api/c/imageio_helper.h](src/api/c/imageio_helper.h)
- [src/api/cpp/blas.cpp](src/api/cpp/blas.cpp)
- [src/api/cpp/imageio.cpp](src/api/cpp/imageio.cpp)
- [src/api/unified/blas.cpp](src/api/unified/blas.cpp)
- [src/api/unified/error.cpp](src/api/unified/error.cpp)
- [src/api/unified/image.cpp](src/api/unified/image.cpp)
- [src/api/unified/signal.cpp](src/api/unified/signal.cpp)
- [src/api/unified/symbol_manager.cpp](src/api/unified/symbol_manager.cpp)
- [src/api/unified/symbol_manager.hpp](src/api/unified/symbol_manager.hpp)
- [src/backend/opencl/api.cpp](src/backend/opencl/api.cpp)
- [test/regions.cpp](test/regions.cpp)

</details>



The Image Processing module in ArrayFire provides a comprehensive suite of functions for manipulating and analyzing image data. This document covers the image processing capabilities built into ArrayFire, their implementation, and usage patterns.

## Overview

ArrayFire's image processing subsystem offers a wide range of operations commonly used in computer vision and image analysis workflows. These operations work seamlessly with ArrayFire's `af::array` data structure, providing GPU-accelerated implementations across multiple backend platforms (CUDA, OpenCL, CPU, and OneAPI).

The image processing functions are optimized for performance and designed with a consistent API that matches the rest of the ArrayFire library's functionality.

Sources: [include/af/image.h:16-873](), [include/arrayfire.h:229-260]()

## Architecture

The image processing subsystem is integrated into ArrayFire's unified backend architecture, allowing image operations to be executed on any supported hardware backend. 

```mermaid
flowchart TD
    User["User Application"] --> |"Uses"| API["Image Processing API"]
    
    subgraph "Image Processing Operations"
        API --> ColorConv["Color Conversions\n(rgb2gray, hsv2rgb, etc.)"]
        API --> ImgFilter["Image Filters\n(bilateral, minfilt, etc.)"]
        API --> ImgTransform["Image Transformations\n(resize, rotate, etc.)"]
        API --> Morphology["Morphological Operations\n(erode, dilate, etc.)"]
        API --> Features["Feature Detection\n(FAST, etc.)"]
        API --> Utility["Utility Functions\n(loadImage, saveImage, etc.)"]
    end
    
    subgraph "Backend System"
        ColorConv --> BackendMgr["Backend Manager"]
        ImgFilter --> BackendMgr
        ImgTransform --> BackendMgr
        Morphology --> BackendMgr
        Features --> BackendMgr
        Utility --> BackendMgr
        
        BackendMgr --> CPU["CPU Backend"]
        BackendMgr --> CUDA["CUDA Backend"]
        BackendMgr --> OpenCL["OpenCL Backend"]
        BackendMgr --> OneAPI["OneAPI Backend"]
    end
    
    subgraph "Core Array System"
        CPU --> ArraySystem["af::array System"]
        CUDA --> ArraySystem
        OpenCL --> ArraySystem
        OneAPI --> ArraySystem
    end
```

Sources: [src/api/unified/image.cpp:1-283](), [src/api/unified/symbol_manager.hpp:1-172](), [src/api/unified/symbol_manager.cpp:1-255]()

### Backend Integration

Image processing functions follow ArrayFire's unified backend approach, where:

1. Functions are defined in C and C++ interfaces in the header files
2. The unified implementation routes calls to the appropriate backend
3. Backend-specific implementations leverage hardware acceleration where available

```mermaid
flowchart LR
    subgraph "API Layer"
        CppAPI["C++ API\n(af::resize, af::bilateral, etc.)"]
        CAPI["C API\n(af_resize, af_bilateral, etc.)"]
    end
    
    subgraph "Unified Backend"
        CppAPI --> Check["Check Arrays\nCHECK_ARRAYS()"]
        CAPI --> Check
        Check --> Router["Backend Router\nCALL() macro"]
    end
    
    subgraph "Backend Selection"
        Router --> |"getFunctionPointer()"| Backends["Active Backend Implementation"]
        Backends --> CPU["CPU Implementation"]
        Backends --> CUDA["CUDA Implementation"]
        Backends --> OpenCL["OpenCL Implementation"]
        Backends --> OneAPI["OneAPI Implementation"]
    end
    
    subgraph "Implementation Details"
        CPU --> CPUImpl["Multi-threaded CPU code"]
        CUDA --> CUDAImpl["CUDA kernels"]
        OpenCL --> OpenCLImpl["OpenCL kernels"]
        OneAPI --> OneAPIImpl["SYCL code"]
    end
```

Sources: [src/api/unified/image.cpp:1-283](), [src/api/unified/symbol_manager.hpp:144-165]()

## Core Components

### Image Representation

Images in ArrayFire are represented using the `af::array` data structure, which provides a unified way to work with multi-dimensional data. For images, the array dimensions typically have the following meanings:

| Dimension | Meaning for Images |
|-----------|-------------------|
| dims[0]   | Height (rows)     |
| dims[1]   | Width (columns)   |
| dims[2]   | Channels (1 for grayscale, 3 for RGB, 4 for RGBA) |
| dims[3]   | Batch (multiple images) |

The memory layout follows a column-major order, which is important to note when interfacing with other libraries that may use row-major ordering.

Sources: [include/af/image.h:16-873](), [src/api/c/imageio.cpp:1-329]()

### Supported Color Spaces

ArrayFire supports various color spaces for image representation:

| Color Space | Description | Channels |
|-------------|-------------|----------|
| AF_GRAY     | Grayscale   | 1        |
| AF_RGB      | RGB color   | 3        |
| AF_HSV      | HSV color   | 3        |
| AF_YCbCr    | YCbCr color | 3        |

Sources: [include/af/defines.h:342-349](), [docs/details/image.dox:1-188]()

### Image I/O

The image processing subsystem includes functions for loading and saving images using the FreeImage library:

```mermaid
flowchart TD
    App["Application Code"] --> |"loadImage()"| LoadImg["Image Loading API"]
    App --> |"saveImage()"| SaveImg["Image Saving API"]
    
    LoadImg --> FreeImg["FreeImage Module"]
    SaveImg --> FreeImg
    
    FreeImg --> |"FreeImage_Load()"| FileIO["File I/O Operations"]
    FreeImg --> |"FreeImage_Save()"| FileIO
    
    FileIO --> Formats["Supported Formats\n(JPG, PNG, BMP, etc.)"]
    
    LoadImg --> |"Conversion"| AfArray["af::array"]
    SaveImg --> |"Conversion"| AfArray
```

Sources: [src/api/c/imageio.cpp:1-329](), [src/api/c/imageio2.cpp:1-407](), [src/api/c/imageio_helper.h:1-108]()

## Key Functionalities

### Color Space Conversions

ArrayFire provides various functions to convert images between different color spaces:

| Function | Description |
|----------|-------------|
| `rgb2gray()` | Convert RGB to grayscale |
| `gray2rgb()` | Convert grayscale to RGB |
| `rgb2hsv()` | Convert RGB to HSV |
| `hsv2rgb()` | Convert HSV to RGB |
| `rgb2ycbcr()` | Convert RGB to YCbCr |
| `ycbcr2rgb()` | Convert YCbCr to RGB |
| `colorSpace()` | General color space conversion |

Color conversions handle the transformation of pixel values according to standard formulas specific to each color space.

Sources: [include/af/image.h:475-503](), [include/af/image.h:542-571](), [docs/details/image.dox:1-188]()

### Image Transformations

ArrayFire supports various geometric transformations of images:

| Function | Description |
|----------|-------------|
| `resize()` | Resize an image |
| `rotate()` | Rotate an image |
| `transform()` | Apply an arbitrary transformation matrix |
| `translate()` | Translate (shift) an image |
| `scale()` | Scale an image |
| `skew()` | Skew an image |

These functions support different interpolation methods for high-quality results:

- `AF_INTERP_NEAREST`: Nearest neighbor interpolation
- `AF_INTERP_LINEAR`: Linear interpolation
- `AF_INTERP_BILINEAR`: Bilinear interpolation
- `AF_INTERP_CUBIC`: Cubic interpolation
- `AF_INTERP_BICUBIC`: Bicubic interpolation

Sources: [include/af/image.h:161-286](), [include/af/defines.h:246-265](), [docs/details/image.dox:544-705]()

### Image Filtering

ArrayFire provides various filtering operations for image enhancement and noise reduction:

| Function | Description |
|----------|-------------|
| `bilateral()` | Edge-preserving bilateral filter |
| `meanShift()` | Mean shift filtering |
| `minfilt()` | Minimum filter |
| `maxfilt()` | Maximum filter |
| `sobel()` | Sobel edge detection |
| `histogram()` | Compute the histogram of an image |
| `histEqual()` | Histogram equalization |
| `gaussianKernel()` | Generate a Gaussian kernel |
| `anisotropicDiffusion()` | Edge-preserving smoothing using anisotropic diffusion |
| `canny()` | Canny edge detector |

Sources: [include/af/image.h:286-384](), [docs/details/image.dox:185-394]()

### Morphological Operations

Morphological operations for binary image processing include:

| Function | Description |
|----------|-------------|
| `dilate()` | Dilation operation (expands bright regions) |
| `erode()` | Erosion operation (shrinks bright regions) |
| `dilate3()` | 3D dilation for volumetric data |
| `erode3()` | 3D erosion for volumetric data |

Sources: [include/af/image.h:370-416](), [docs/details/image.dox:376-453]()

### Region Analysis

ArrayFire provides functions for connected-component analysis and region labeling:

| Function | Description |
|----------|-------------|
| `regions()` | Label connected components in a binary image |
| `confidenceCC()` | Region growing segmentation based on confidence criteria |

```mermaid
flowchart LR
    Input["Binary Input Image"] --> Regions["regions()\nConnectivity Analysis"]
    Regions --> |"4-connectivity"| FourConn["Components with\nN/E/S/W neighbors"]
    Regions --> |"8-connectivity"| EightConn["Components with\nN/E/S/W/NE/NW/SE/SW neighbors"]
    
    FourConn --> LabeledImg["Labeled Image\n(unique label per component)"]
    EightConn --> LabeledImg
```

Sources: [include/af/image.h:419-445](), [docs/details/image.dox:218-236](), [test/regions.cpp:1-274]()

### Image Deconvolution

ArrayFire provides functions for image deconvolution and restoration:

| Function | Description |
|----------|-------------|
| `iterativeDeconv()` | Iterative deconvolution (Landweber, Richardson-Lucy) |
| `inverseDeconv()` | Inverse deconvolution (Tikhonov) |

Sources: [include/af/image.h:762-799](), [include/af/defines.h:532-540]()

### Utility Functions

Several utility functions support common image processing tasks:

| Function | Description |
|----------|-------------|
| `moments()` | Calculate image moments |
| `sat()` | Summed area table generation |
| `unwrap()` / `wrap()` | Convert image patches to columns and back |
| `grad()` | Calculate image gradients |

Sources: [include/af/image.h:16-30](), [include/af/image.h:597-642](), [include/af/image.h:698-713]()

## Image I/O Details

ArrayFire supports loading and saving images in various formats through the FreeImage library:

| Function | Description |
|----------|-------------|
| `loadImage()` | Load an image from disk |
| `saveImage()` | Save an array as an image to disk |
| `loadImageNative()` | Load an image preserving the original data type |
| `saveImageNative()` | Save an image preserving the data type |
| `loadImageMem()` | Load an image from memory |
| `saveImageMem()` | Save an image to memory |
| `deleteImageMem()` | Delete memory allocated by saveImageMem |
| `isImageIOAvailable()` | Check if image I/O is available |

The image I/O system supports various formats including JPEG, PNG, BMP, TIFF, and others.

```mermaid
flowchart TD
    subgraph "Image Loading"
        LoadImg["loadImage()"] --> FILoad["FreeImage_Load()"]
        FILoad --> FIGetBits["FreeImage_GetBits()"]
        FIGetBits --> ConvertArray["Convert to af::array"]
    end
    
    subgraph "Image Saving"
        SaveImg["saveImage()"] --> ConvertFI["Convert af::array to FreeImage format"]
        ConvertFI --> FISave["FreeImage_Save()"]
    end
    
    subgraph "Data Types"
        ConvertArray --> DataTypes["Supported Data Types"]
        DataTypes --> U8["8-bit (u8)"]
        DataTypes --> U16["16-bit (u16)"]
        DataTypes --> F32["32-bit float (f32)"]
    end
    
    subgraph "Color Formats"
        ConvertArray --> ColorFmts["Color Formats"]
        ColorFmts --> Gray["Grayscale (1 channel)"]
        ColorFmts --> RGB["RGB (3 channels)"]
        ColorFmts --> RGBA["RGBA (4 channels)"]
    end
```

Sources: [src/api/c/imageio.cpp:1-329](), [src/api/c/imageio2.cpp:1-407](), [src/api/cpp/imageio.cpp:1-65]()

## Usage Examples

### Basic Image Operations

Here's an example of loading an image, converting it to grayscale, applying a filter, and saving the result:

```cpp
// Load an image in color
array img = loadImage("input.jpg", true);

// Convert to grayscale
array gray = rgb2gray(img);

// Apply bilateral filter for noise reduction
array filtered = bilateral(gray, 3.0, 0.1);

// Save the result
saveImage("output.jpg", filtered);
```

### Region Labeling Example

The `regions()` function can be used to identify connected components in binary images:

```cpp
// Create a binary image
array binary = (img > 0.5).as(b8);

// Find connected components with 8-connectivity
array labeled = regions(binary, AF_CONNECTIVITY_8);
```

Sources: [test/regions.cpp:142-180]()

### Image Segmentation with Confidence Connected Components

The following example demonstrates using confidence connected components for image segmentation:

```cpp
// Load a grayscale image
array input = loadImage("input.jpg", false);

// Define seed points for region growing
unsigned seedx = 100;
unsigned seedy = 150;

// Apply confidence connected components
array segmented = confidenceCC(input, 1, &seedx, &seedy, 
                              3,     // radius
                              2,     // multiplier
                              3,     // iterations
                              255);  // output value
```

Sources: [examples/image_processing/confidence_connected_components.cpp:1-72]()

## Performance Considerations

- ArrayFire's image processing functions leverage hardware acceleration through its backend system
- Larger images benefit more from GPU acceleration
- Batch processing (using the 4th dimension) can significantly improve throughput
- Using the appropriate data type can impact performance (u8 is often sufficient for 8-bit images)
- Some operations may require data transfers between CPU and GPU memory, which can be expensive

Sources: [src/api/unified/symbol_manager.hpp:1-172](), [src/api/unified/symbol_manager.cpp:1-255]()

---

# Page: Random Number Generation

# Random Number Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md)
- [README.md](README.md)
- [docs/details/algorithm.dox](docs/details/algorithm.dox)
- [docs/details/arith.dox](docs/details/arith.dox)
- [docs/details/blas.dox](docs/details/blas.dox)
- [docs/details/data.dox](docs/details/data.dox)
- [docs/details/random.dox](docs/details/random.dox)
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
- [examples/unified/basic.cpp](examples/unified/basic.cpp)
- [include/af/algorithm.h](include/af/algorithm.h)
- [include/af/arith.h](include/af/arith.h)
- [include/af/blas.h](include/af/blas.h)
- [include/af/random.h](include/af/random.h)

</details>



This document provides a comprehensive overview of ArrayFire's random number generation capabilities. The random number generation system in ArrayFire allows users to create random arrays with various distributions and provides mechanisms to control random number behavior through engine selection and seed management.

## Overview

ArrayFire provides a robust random number generation system across all supported backends (CPU, CUDA, OpenCL, and oneAPI). The system consists of:

1. An engine management API with different algorithm options
2. Functions for generating random numbers from different distributions
3. Mechanisms for reproducibility through seed control

This system is essential for many operations in computer vision, simulation, machine learning initialization, and stochastic algorithms.

### Random Generation in ArrayFire Architecture

```mermaid
graph TD
    User["User Application"] --> |"randu()/randn()"|API["ArrayFire API"]
    User --> |"randomEngine()"|EngineAPI["Engine Management API"]
    
    API --> |"Using default"|DefaultEngine["Default Random Engine"]
    EngineAPI --> |"Create custom"|CustomEngine["Custom Random Engine"]
    
    subgraph "Random Generation System"
        DefaultEngine
        CustomEngine
        Distribution["Distribution Algorithms"]
    end
    
    DefaultEngine --> Distribution
    CustomEngine --> Distribution
    
    Distribution --> |"JIT Compilation"|Backend["Backend Implementation"]
    
    subgraph "Backend Layer"
        Backend --> CPU["CPU Implementation"]
        Backend --> CUDA["CUDA Implementation"]
        Backend --> OpenCL["OpenCL Implementation"] 
        Backend --> OneAPI["OneAPI Implementation"]
    end
    
    CPU --> |"Box-Muller"|NormalDist["Normal Distribution"]
    CPU --> UniformDist["Uniform Distribution"]
    CUDA --> |"Box-Muller"|NormalDist
    CUDA --> UniformDist
    OpenCL --> |"Box-Muller"|NormalDist
    OpenCL --> UniformDist
    OneAPI --> |"Box-Muller"|NormalDist
    OneAPI --> UniformDist
```

Sources:
- [include/af/random.h]()
- [docs/details/random.dox]()
- [docs/pages/release_notes.md]()

## Random Engine System

ArrayFire provides a flexible random engine system through the `af::randomEngine` class in C++ or the `af_random_engine` handle in C. This allows users to control the random number generation algorithm and reproducibility.

### Available Engine Types

ArrayFire supports several random number generation algorithms:

```mermaid
graph TD
    Root["af::randomEngineType"] --> Default["AF_RANDOM_ENGINE_DEFAULT<br>(Platform-specific default)"]
    Root --> Philox["AF_RANDOM_ENGINE_PHILOX<br>(Philox algorithm)"]
    Root --> Threefry["AF_RANDOM_ENGINE_THREEFRY<br>(Threefry algorithm)"]
    Root --> Mersenne["AF_RANDOM_ENGINE_MERSENNE<br>(Mersenne Twister)"]
    Root --> Philox_4x32["AF_RANDOM_ENGINE_PHILOX_4X32_10<br>(Philox variant)"]
    
    Default --> |"May resolve to"|Philox
    Default --> |"May resolve to"|Threefry
    Default --> |"May resolve to"|Mersenne
    
    subgraph "Engine Properties"
        Philox -.- PhiloxProps["- Fast, GPU-friendly<br>- Small state size<br>- Good statistical quality"]
        Threefry -.- ThreefryProps["- Fast<br>- Good parallelization<br>- Similar to Philox"]
        Mersenne -.- MersenneProps["- CPU-optimized<br>- Very long period<br>- Excellent statistical quality"]
    end
```

Sources:
- [include/af/random.h:56-92]()
- [docs/details/random.dox:1-52]()

### Engine Management

The random engine is created and managed through the following API:

| Function | Description |
|----------|-------------|
| `randomEngine()` | Create a random engine with specified type and seed |
| `randomEngine::setSeed()` | Set the seed for a random engine |
| `randomEngine::getSeed()` | Get the current seed of a random engine |
| `randomEngine::getType()` | Get the type of a random engine |
| `setDefaultRandomEngineType()` | Set the default random engine type |
| `getDefaultRandomEngine()` | Get the default random engine |
| `setDefaultRandomEngine()` | Set the default random engine |
| `releaseRandomEngine()` | Release resources for a random engine |

Sources:
- [include/af/random.h:41-177]()
- [docs/details/random.dox:17-25]()

## Random Number Generation Functions

ArrayFire provides two primary functions for generating random numbers:

### Uniform Distribution (randu)

The `randu` function generates random numbers with a uniform distribution:

```
array randu(const dim4 &dims, const dtype ty=f32, randomEngine &engine=getDefaultRandomEngine());
```

For floating-point types (f16, f32, f64), values are in the range [0,1).
For integer types, values span the entire range of the type.

### Normal Distribution (randn)

The `randn` function generates random numbers with a normal (Gaussian) distribution:

```
array randn(const dim4 &dims, const dtype ty=f32, randomEngine &engine=getDefaultRandomEngine());
```

Values follow a normal distribution with mean 0 and variance 1. The Box-Muller transform is used internally to generate normally distributed values.

Sources:
- [include/af/random.h:351-423]()
- [docs/details/random.dox:29-49]()
- [docs/pages/release_notes.md:200-214]()

## Implementation Details

### Random Number Generation Workflow

```mermaid
sequenceDiagram
    participant User
    participant API as "ArrayFire API"
    participant Engine as "Random Engine"
    participant Backend as "Backend Implementation"
    participant Memory as "Memory Manager"
    
    User->>API: Call randu(dims) or randn(dims)
    API->>Engine: Get default engine
    Engine->>Engine: Check if engine initialized
    Engine-->>API: Return engine handle
    
    API->>Backend: Generate random numbers
    Backend->>Memory: Allocate memory for result
    Backend->>Backend: Apply distribution algorithm
    Backend-->>API: Return array with random data
    API-->>User: Return af::array
    
    Note over Backend: For randn, Box-Muller<br>transform is applied
```

Sources:
- [include/af/random.h:351-423]()
- [docs/pages/release_notes.md:200-214]()

### Backend-specific Implementation Notes

Each backend implements random number generation differently:

- **CPU Backend**: Uses standard C++ random number generation facilities
- **CUDA Backend**: Uses CUDA's cuRAND library for efficient GPU-based generation
- **OpenCL Backend**: Custom implementation optimized for OpenCL devices
- **oneAPI Backend**: Optimized for Intel architecture

Recent releases have focused on ensuring consistent behavior across all backends to improve reproducibility when switching backends.

Sources:
- [docs/pages/release_notes.md:200-214]()
- [docs/pages/release_notes.md:394-395]()

## Advanced Usage

### Custom Random Engines

For applications requiring specific random number behavior, custom engines can be created:

```cpp
// Create a Mersenne Twister engine with seed 123
af::randomEngine engine(AF_RANDOM_ENGINE_MERSENNE, 123);

// Generate random numbers using this engine
array randArray = randu(5, 5, f32, engine);
```

### Reproducibility

To ensure reproducible results across runs:

1. Create a random engine with a fixed seed
2. Use the same engine for all random number generation
3. Ensure the same backend is used (using unified backend with `setBackend()`)

### Thread Safety

As of ArrayFire 3.7.0+, the random number generation system is thread-safe, allowing multiple threads to generate random numbers concurrently.

Sources:
- [include/af/random.h:41-177]()
- [docs/pages/release_notes.md:725-738]()

## Recent Improvements

Over the past releases, several improvements have been made to ArrayFire's random number generation system:

1. **Quality Improvements** (v3.8.0): Enhanced the statistical quality of the random number generator
2. **Box-Muller Fixes** (v3.7.3): Fixed issues in Box-Muller algorithm for normal distribution 
3. **Cross-backend Consistency** (v3.6.2): Made random number generation consistent across CPU, CUDA, and OpenCL backends
4. **f16 Support** (v3.7.3): Added support for half-precision (f16) in random number generation

Sources:
- [docs/pages/release_notes.md:180-182]()
- [docs/pages/release_notes.md:200-214]()
- [docs/pages/release_notes.md:394-395]()

## Memory Management

Random number generation follows ArrayFire's standard memory management practices:

1. Arrays created by `randu()` and `randn()` are managed by ArrayFire's memory manager
2. Random engines created with `randomEngine()` must be explicitly released with `releaseRandomEngine()`
3. The default random engine is automatically managed by ArrayFire

Sources:
- [include/af/random.h:144-151]()
- [docs/pages/getting_started.md:45-72]()

---

# Page: Graphics System

# Graphics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md)
- [README.md](README.md)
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
- [examples/unified/basic.cpp](examples/unified/basic.cpp)
- [include/af/graphics.h](include/af/graphics.h)
- [src/api/c/hist.cpp](src/api/c/hist.cpp)
- [src/api/c/image.cpp](src/api/c/image.cpp)
- [src/api/c/plot.cpp](src/api/c/plot.cpp)
- [src/api/c/surface.cpp](src/api/c/surface.cpp)
- [src/api/c/vector_field.cpp](src/api/c/vector_field.cpp)
- [src/api/c/window.cpp](src/api/c/window.cpp)
- [src/api/cpp/graphics.cpp](src/api/cpp/graphics.cpp)
- [src/api/unified/graphics.cpp](src/api/unified/graphics.cpp)

</details>



The ArrayFire Graphics System provides visualization capabilities for array data, allowing users to render plots, images, histograms, surfaces, and vector fields in interactive windows. This system is built on top of [Forge](https://github.com/arrayfire/forge), a visualization library designed for efficient rendering of data from accelerated computing applications.

## Architecture Overview

The Graphics System is organized into several key components that work together to provide visualization capabilities.

```mermaid
graph TD
    User["User Code"] --> API["ArrayFire Graphics API"]
    API --> Window["af::Window / af_window"]
    API --> ForgeManager["ForgeManager"]
    API --> VisFuncs["Visualization Functions"]
    
    Window --> Forge["Forge Library"]
    ForgeManager --> Forge
    VisFuncs --> ForgeManager
    
    subgraph "Visualization Types"
        VisFuncs --> Plot["Plot (2D/3D)"]
        VisFuncs --> Image["Image"]
        VisFuncs --> Hist["Histogram"]
        VisFuncs --> Surface["Surface"]
        VisFuncs --> VField["Vector Field"]
    end
    
    Forge --> Render["Render to Screen"]
```

Sources:
- [include/af/graphics.h]()
- [src/api/cpp/graphics.cpp]()
- [src/api/c/window.cpp]()
- [src/api/unified/graphics.cpp]()

## Core Components

### Window Class

The primary interface for creating visualization windows is the `af::Window` class (C++) or the `af_window` type (C). This class manages a Forge window and provides methods for controlling window properties and rendering visualizations.

```mermaid
classDiagram
    class Window {
        -af_window wnd
        -int _r
        -int _c
        -ColorMap _cmap
        +Window()
        +Window(title)
        +Window(width, height, title)
        +get() af_window
        +setPos(x, y)
        +setTitle(title)
        +setSize(w, h)
        +setColorMap(colormap)
        +image(array, title)
        +plot(array, title)
        +plot(X, Y, title)
        +plot(X, Y, Z, title)
        +scatter(array, marker, title)
        +hist(X, minval, maxval, title)
        +surface(S, title)
        +vectorField(points, directions, title)
        +setAxesLimits()
        +setAxesTitles()
        +grid(rows, cols)
        +show()
        +close()
    }
```

Sources:
- [include/af/graphics.h:37-564]()
- [src/api/cpp/graphics.cpp:17-219]()

### Cell Structure

The `af_cell` structure defines a grid cell within a window and contains properties for that cell:

```cpp
typedef struct {
    int row;
    int col;
    const char* title;
    af_colormap cmap;
} af_cell;
```

This structure is used in both the C and C++ APIs to specify where a visualization should be placed in a grid layout.

Sources:
- [include/af/graphics.h:17-22]()

## Rendering Workflow

The following diagram illustrates the workflow when rendering a visualization:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Window as "af::Window"
    participant API as "ArrayFire C API"
    participant ForgeManager as "ForgeManager"
    participant Forge as "Forge Library"
    participant Display as "Display"

    User->>Window: window.plot(X, Y, "title")
    Window->>API: af_draw_plot_2d(wind, X, Y, props)
    API->>ForgeManager: getChart(window, row, col)
    ForgeManager->>Forge: fg_create_2d_chart()
    API->>ForgeManager: getPlot(chart, dims)
    ForgeManager->>Forge: fg_create_plot()
    API->>Forge: copy_plot(array, plot)
    API->>Forge: fg_draw_chart_to_cell()
    User->>Window: window.show()
    Window->>API: af_show(window)
    API->>Forge: fg_render()
    Forge->>Display: Display results
```

Sources:
- [src/api/c/plot.cpp:131-195]()
- [src/api/cpp/graphics.cpp:71-74]()
- [src/api/cpp/graphics.cpp:203-207]()

## Visualization Functions

ArrayFire provides several visualization functions for different types of data:

### Image Rendering

The `image()` function renders arrays as 2D images. It supports grayscale, RGB, and RGBA formats.

```cpp
window.image(array, "Image Title");
```

Sources:
- [src/api/c/image.cpp:84-126]()
- [src/api/cpp/graphics.cpp:61-64]()

### Plot Functions

The `plot()` function renders arrays as 2D or 3D plots:

```cpp
// Single array (2D or 3D data)
window.plot(points, "Plot Title");

// 2D Plot with separate X and Y arrays
window.plot(X, Y, "Plot Title");

// 3D Plot with separate X, Y, and Z arrays
window.plot(X, Y, Z, "Plot Title");
```

Sources:
- [src/api/c/plot.cpp:131-195]()
- [src/api/c/plot.cpp:197-272]()
- [src/api/c/plot.cpp:274-342]()
- [src/api/cpp/graphics.cpp:71-86]()

### Scatter Plots

The `scatter()` function renders arrays as 2D or 3D scatter plots with various marker types:

```cpp
// 2D Scatter
window.scatter(X, Y, af::markerType::POINT, "Scatter Title");

// 3D Scatter
window.scatter(X, Y, Z, af::markerType::CIRCLE, "Scatter Title");
```

Sources:
- [src/api/c/plot.cpp:396-425]()
- [src/api/cpp/graphics.cpp:88-111]()

### Histograms

The `hist()` function renders frequency distributions as histograms:

```cpp
window.hist(X, minval, maxval, "Histogram Title");
```

Sources:
- [src/api/c/hist.cpp:103-161]()
- [src/api/cpp/graphics.cpp:113-117]()

### Surface Plots

The `surface()` function renders 3D surfaces:

```cpp
// Surface from a 2D array
window.surface(S, "Surface Title");

// Surface with explicit X, Y coordinates
window.surface(X, Y, S, "Surface Title");
```

Sources:
- [src/api/c/surface.cpp:146-216]()
- [src/api/cpp/graphics.cpp:119-130]()

### Vector Fields

The `vectorField()` function renders vector fields in 2D or 3D:

```cpp
// Vector field from points and directions arrays
window.vectorField(points, directions, "Vector Field Title");

// 2D Vector field with explicit components
window.vectorField(X, Y, U, V, "Vector Field Title");

// 3D Vector field with explicit components
window.vectorField(X, Y, Z, U, V, W, "Vector Field Title");
```

Sources:
- [src/api/c/vector_field.cpp:139-209]()
- [src/api/cpp/graphics.cpp:132-155]()

## Grid Layout

ArrayFire allows creating grid layouts within a window to display multiple visualizations:

```mermaid
graph TD
    subgraph "Window with 2x2 Grid"
        Window["Window"] --> Grid["Grid (2x2)"]
        Grid --> Cell00["Cell (0,0)"]
        Grid --> Cell01["Cell (0,1)"]
        Grid --> Cell10["Cell (1,0)"]
        Grid --> Cell11["Cell (1,1)"]
        
        Cell00 --> Chart1["Plot"]
        Cell01 --> Chart2["Image"]
        Cell10 --> Chart3["Histogram"]
        Cell11 --> Chart4["Surface"]
    end
```

The grid layout is accessed using the `window(row, col)` syntax, which returns a reference to the Window object with the current cell coordinates set.

```cpp
window.grid(2, 2);
window(0, 0).plot(x1, y1, "Plot 1");
window(0, 1).image(img, "Image");
window(1, 0).hist(h, minval, maxval, "Histogram");
window(1, 1).surface(s, "Surface");
window.show();
```

Sources:
- [include/af/graphics.h:513-563]()
- [src/api/c/window.cpp:61-68]()
- [src/api/cpp/graphics.cpp:157-163]()

## Axes Customization

The Graphics System provides functions to customize the axes of charts:

### Setting Axes Limits

```cpp
// Set limits for 2D plots
window.setAxesLimits(xmin, xmax, ymin, ymax);

// Set limits for 3D plots
window.setAxesLimits(xmin, xmax, ymin, ymax, zmin, zmax);

// Automatically compute limits from data
window.setAxesLimits(x, y, exact);
window.setAxesLimits(x, y, z, exact);
```

### Setting Axes Titles

```cpp
window.setAxesTitles("X Axis", "Y Axis", "Z Axis");
```

### Setting Axes Label Format

```cpp
window.setAxesLabelFormat("%.2f", "%.2f", "%.2f");
```

Sources:
- [include/af/graphics.h:393-503]()
- [src/api/c/window.cpp:70-176]()
- [src/api/cpp/graphics.cpp:162-201]()

## Color Maps

ArrayFire supports different color maps for visualizations:

| Color Map | Description |
|-----------|-------------|
| AF_COLORMAP_DEFAULT | Default colormap (SPECTRUM) |
| AF_COLORMAP_SPECTRUM | Rainbow spectrum colors |
| AF_COLORMAP_COLORS | Solid colors |
| AF_COLORMAP_RED | Red hue map |
| AF_COLORMAP_MOOD | Mood colors |
| AF_COLORMAP_HEAT | Heat map |
| AF_COLORMAP_BLUE | Blue hue map |
| AF_COLORMAP_INFERNO | Black to yellow heat map |
| AF_COLORMAP_MAGMA | Black to pink heat map |
| AF_COLORMAP_PLASMA | Blue to pink heat map |
| AF_COLORMAP_VIRIDIS | Blue to yellow color map |

```cpp
window.setColorMap(AF_COLORMAP_HEAT);
```

Sources:
- [include/af/graphics.h]()
- [src/api/cpp/graphics.cpp:59]()

## Configuration Options

The Graphics System behavior can be configured using environment variables:

### AF_DISABLE_GRAPHICS

Setting this to 1 will disable window creation and graphics functions, which is useful when running on systems without display capabilities:

```bash
AF_DISABLE_GRAPHICS=1 ./my_program
```

Sources:
- [docs/pages/configuring_arrayfire_environment.md:127-137]()

## Examples of Usage

Here's a complete example showing how to create a visualization using ArrayFire's Graphics System:

```cpp
// Create a window
af::Window window(800, 600, "ArrayFire Visualization");

// Generate some data
af::array x = af::seq(0, 10, 0.01);
af::array y = af::sin(x);

// Create a 2x2 grid layout
window.grid(2, 2);

// Add different visualizations to each grid cell
window(0, 0).plot(x, y, "Sin Wave");

af::array img = af::randu(640, 480, 3);
window(0, 1).image(img, "Random Image");

af::array hist_data = af::randu(1000);
window(1, 0).hist(hist_data, 0.0, 1.0, "Histogram");

af::array Z = af::sin(x) * af::cos(af::transpose(x));
window(1, 1).surface(Z, "Surface Plot");

// Show the window
window.show();
```

This example demonstrates creating a window with a 2x2 grid layout, adding different types of visualizations to each cell, and displaying the window.

## Integration with Backend System

The Graphics System is designed to work seamlessly with ArrayFire's backend system (CPU, CUDA, OpenCL, oneAPI). When rendering visualizations, the system efficiently transfers data from the compute arrays to the visualization objects.

```mermaid
graph TD
    subgraph "ArrayFire Graphics System"
        Window["af::Window / af_window"]
        ForgeManager["ForgeManager"]
        VisFuncs["Visualization Functions"]
    end
    
    subgraph "ArrayFire Backend System"
        CUDA["CUDA Backend"]
        OpenCL["OpenCL Backend"]
        CPU["CPU Backend"]
        OneAPI["OneAPI Backend"]
    end
    
    subgraph "Forge Visualization"
        FWindow["fg_window"]
        FChart["fg_chart"]
        FRender["fg_render"]
    end
    
    Window --> ForgeManager
    ForgeManager --> FWindow
    VisFuncs --> ForgeManager
    
    CUDA --> VisFuncs
    OpenCL --> VisFuncs
    CPU --> VisFuncs
    OneAPI --> VisFuncs
    
    ForgeManager --> FChart
    FChart --> FRender
```

Sources:
- [src/api/unified/graphics.cpp]()
- [src/api/c/plot.cpp]()
- [src/api/c/image.cpp]()

## Conclusion

The ArrayFire Graphics System provides a powerful and flexible way to visualize array data. With its integration with the Forge library and support for multiple backends, it offers high-performance visualization capabilities for a wide range of applications.

---

# Page: CPU Backend

# CPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/c/blas.cpp](src/api/c/blas.cpp)
- [src/backend/cpu/blas.cpp](src/backend/cpu/blas.cpp)
- [src/backend/cpu/blas.hpp](src/backend/cpu/blas.hpp)
- [src/backend/cuda/blas.hpp](src/backend/cuda/blas.hpp)
- [src/backend/opencl/blas.cpp](src/backend/opencl/blas.cpp)
- [src/backend/opencl/blas.hpp](src/backend/opencl/blas.hpp)
- [test/blas.cpp](test/blas.cpp)

</details>



This document provides a comprehensive guide to the CPU backend implementation in ArrayFire. The CPU backend enables ArrayFire to execute tensor operations on CPUs, providing a fallback option when GPU acceleration is unavailable or for specific workloads that perform better on CPU.

## Overview

The CPU backend is one of four computational backends in ArrayFire, alongside CUDA, OpenCL, and OneAPI backends (see [Backends](#5) for an overview of all backends). It implements the ArrayFire backend interface for execution on CPU hardware, leveraging optimized libraries like Intel MKL and standard BLAS/LAPACK implementations.

```mermaid
flowchart TD
    subgraph "ArrayFire Backend System"
        UnifiedBackend["Unified Backend Layer"]
        BackendManager["Backend Manager"]
        
        UnifiedBackend --> BackendManager
        
        subgraph "Backend Libraries"
            CPUBackend["CPU Backend (libafcpu)"]
            CUDABackend["CUDA Backend (libafcuda)"]
            OpenCLBackend["OpenCL Backend (libafopencl)"]
            OneAPIBackend["OneAPI Backend (libafoneapi)"]
        end
        
        BackendManager --> CPUBackend
        BackendManager --> CUDABackend
        BackendManager --> OpenCLBackend
        BackendManager --> OneAPIBackend
    end
    
    subgraph "CPU Backend Components"
        CPUBackend --> CPUArray["cpu::Array<T>"]
        CPUBackend --> CPUMemMgr["CPU Memory Manager"]
        CPUBackend --> CPUJit["CPU JIT System"]
        CPUBackend --> CPUBlas["CPU BLAS Operations"]
        CPUBackend --> CPUKernels["CPU Parallel Kernels"]
    end
    
    subgraph "External Libraries"
        CPUBlas --> MKL["Intel MKL (if available)"]
        CPUBlas --> CBLAS["Standard CBLAS"]
        CPUBlas --> LAPACKE["LAPACKE"]
        CPUKernels --> ThreadingLib["Threading Libraries"]
    end
```

Sources:
- [src/backend/cpu/blas.hpp]()
- [src/backend/cpu/blas.cpp:43-45]()

## Architecture

The CPU backend follows the same architectural pattern as other backends in ArrayFire, implementing the standard backend interface. It's dynamically loaded by the backend manager when selected, allowing ArrayFire to seamlessly switch between different computing hardware.

### Core Components

```mermaid
classDiagram
    class Array~T~ {
        +dims() dim4
        +get() T*
        +strides() dim4
        +eval() void
        +elements() dim_t
    }
    
    class CPUMemoryManager {
        +alloc() void*
        +free() void
        +getMemoryPressure() float
        +signalMemoryCleanup() void
    }
    
    class CPUQueue {
        +sync() void
        +enqueue() void
        +getBackendIndex() int
    }
    
    namespace cpu {
        Array~T~ --> CPUMemoryManager: uses
        Array~T~ --> CPUQueue: uses
    }
    
    class BLASOperations {
        +gemm() void
        +gemv() void
        +dot() Array~T~
    }
    
    class JITSystem {
        +kernel::dot~T~() void
        +kernel::matmul() void
    }
    
    BLASOperations --> Array~T~: operates on
    JITSystem --> Array~T~: generates code for
    
    class MKLOptimizations {
        +cblas_sgemm_batch() void
        +cblas_dgemm_batch() void
    }
    
    BLASOperations --> MKLOptimizations: uses when available
```

Sources:
- [src/backend/cpu/blas.cpp:132-378]()
- [src/backend/cpu/blas.hpp:16-36]()

### Memory Model

The CPU backend uses a straightforward memory model with direct access to host memory. It implements:

1. A memory manager to handle allocations
2. An execution queue for scheduling operations
3. Direct memory access patterns for CPU computation

Unlike GPU backends, which require explicit data transfers between host and device, the CPU backend operates directly on host memory, simplifying the memory management approach.

## Implementation Details

### BLAS Operations

The CPU backend implements standard BLAS operations like GEMM (General Matrix Multiplication) and dot products, which are fundamental to many higher-level algorithms.

```mermaid
flowchart TD
    subgraph "CPU BLAS Implementation"
        gemm["gemm<T>(out, optLhs, optRhs, alpha, lhs, rhs, beta)"]
        dot["dot<T>(lhs, rhs, optLhs, optRhs)"]
        
        gemm --> MKLCheck{Is MKL\nAvailable?}
        MKLCheck -->|Yes| MKLGemm["Use MKL gemm_batch\nfor batched operations"]
        MKLCheck -->|No| StandardGemm["Use standard CBLAS\nfor each batch"]
        
        dot --> DotImplementation["kernel::dot<T>()"]
    end
    
    gemm --> BatchedCheck{Is Batched\nOperation?}
    BatchedCheck -->|Yes| BatchGemm["Gemm across batches\n(3D/4D arrays)"]
    BatchedCheck -->|No| SingleGemm["Standard 2D matrix\nmultiplication"]
    
    SingleGemm --> VectorCheck{Is Vector\nOperation?}
    VectorCheck -->|Yes| Gemv["Use GEMV (matrix-vector)\ninstead of GEMM"]
    VectorCheck -->|No| RegularGemm["Use regular GEMM\n(matrix-matrix)"]
```

Sources:
- [src/backend/cpu/blas.cpp:183-190]()
- [src/backend/cpu/blas.cpp:250-328]()
- [src/backend/cpu/blas.cpp:353-371]()

### Data Type Handling

The CPU backend handles various data types with specialized implementations:

1. **Basic Floating Point Types**: Optimized implementations for `float` and `double`
2. **Complex Numbers**: Special handling for `cfloat` and `cdouble`
3. **Half Precision**: Converted to single precision for computation, then back to half
4. **Batch Processing**: Efficiently handles multi-dimensional array operations

The following table shows the supported data types and their implementation approach:

| Data Type | Implementation Approach | Source |
|-----------|-------------------------|--------|
| float     | Direct CBLAS calls     | [src/backend/cpu/blas.cpp:389]() |
| double    | Direct CBLAS calls     | [src/backend/cpu/blas.cpp:391]() |
| cfloat    | Special complex handling | [src/backend/cpu/blas.cpp:390]() |
| cdouble   | Special complex handling | [src/backend/cpu/blas.cpp:392]() |
| half      | Cast to float, compute, cast back | [src/backend/cpu/blas.cpp:333-343]() |

Sources:
- [src/backend/cpu/blas.cpp:99-127]()
- [src/backend/cpu/blas.cpp:333-343]()
- [src/backend/cpu/blas.cpp:388-402]()

### MKL Optimization

When Intel MKL is available, the CPU backend leverages its optimized routines for improved performance, especially for batch operations.

```mermaid
flowchart TD
    subgraph "MKL Batch Processing"
        BatchOperation["Batch Matrix Operation\n(Multiple matrices in 3D/4D arrays)"]
        MKLCheck{Is MKL\nAvailable?}
        
        BatchOperation --> MKLCheck
        
        MKLCheck -->|Yes| MKLBatch["Use MKL batch functions:\ngemm_batch_func<T>()"]
        MKLCheck -->|No| ManualBatch["Manual batch processing:\nLoop over each matrix"]
        
        MKLBatch --> SingleCall["Single library call\nfor all matrices"]
        ManualBatch --> MultiCall["Multiple BLAS calls\n(one per matrix)"]
    end
```

The MKL optimization provides significant performance benefits for batch operations by:
1. Reducing function call overhead
2. Enabling internal parallelization across matrices
3. Utilizing MKL's highly optimized vector instructions

Sources:
- [src/backend/cpu/blas.cpp:12-14]()
- [src/backend/cpu/blas.cpp:171-178]()
- [src/backend/cpu/blas.cpp:300-310]()

## Matrix Operations

The core of the CPU backend's linear algebra functionality is implemented in its matrix operations. These operations closely follow standard BLAS interfaces but with ArrayFire-specific optimizations.

### Matrix Multiplication

The CPU backend implements matrix multiplication through the `gemm` function, which handles:

1. Standard matrix-matrix multiplication
2. Matrix-vector multiplication (using GEMV when applicable)
3. Batched operations across multiple matrices
4. Transposed inputs (AF_MAT_TRANS, AF_MAT_CTRANS)

```mermaid
flowchart TD
    subgraph "Matrix Multiplication Flow"
        Input["Input: lhs, rhs arrays\noptLhs, optRhs properties"]
        
        Input --> DimensionSetup["Setup dimensions based on\ntranspose options"]
        DimensionSetup --> BatchCheck{Is batched\noperation?}
        
        BatchCheck -->|No| SingleMatrixPath["Single matrix path"]
        BatchCheck -->|Yes| BatchMatrixPath["Batch matrix path"]
        
        SingleMatrixPath --> VectorCheck{Is RHS a\nvector?}
        VectorCheck -->|Yes| Gemv["Use GEMV\n(matrix-vector)"]
        VectorCheck -->|No| Gemm["Use GEMM\n(matrix-matrix)"]
        
        BatchMatrixPath --> SetupPointers["Setup pointers for\neach matrix in batch"]
        SetupPointers --> MKLAvailable{Is MKL\navailable?}
        
        MKLAvailable -->|Yes| MKLBatch["Use MKL batch functions"]
        MKLAvailable -->|No| ManualLoop["Loop through matrices\ncalling BLAS per matrix"]
    end
```

Sources:
- [src/backend/cpu/blas.cpp:222-330]()
- [src/backend/cpu/blas.hpp:16-32]()

### Special Case: Half Precision

Half precision (16-bit) floating point operations are handled by first converting to single precision, performing the computation, and then converting back to half precision:

```cpp
template<>
void gemm<half>(Array<half> &out, af_mat_prop optLhs, af_mat_prop optRhs,
                const half *alpha, const Array<half> &lhs,
                const Array<half> &rhs, const half *beta) {
    Array<float> outArr    = createValueArray<float>(out.dims(), 0);
    const auto float_alpha = static_cast<float>(*alpha);
    const auto float_beta  = static_cast<float>(*beta);
    gemm<float>(outArr, optLhs, optRhs, &float_alpha, cast<float>(lhs),
                cast<float>(rhs), &float_beta);
    copyArray(out, outArr);
}
```

This approach allows half precision support even when direct hardware support for half precision is unavailable.

Sources:
- [src/backend/cpu/blas.cpp:333-343]()
- [src/backend/cpu/blas.cpp:373-378]()

## External Dependencies

The CPU backend relies on several external libraries for optimal performance:

### BLAS and LAPACK

Standard BLAS and LAPACK implementations are used for fundamental linear algebra operations. The CPU backend provides a wrapper around these libraries with uniform interfaces.

### Intel MKL (Optional)

When available, Intel MKL provides highly optimized implementations of BLAS and other mathematical functions:

1. Batch operations are significantly faster with MKL
2. Vector instructions (AVX, AVX2, AVX-512) are utilized automatically
3. Multi-threading is handled internally by MKL

The detection and use of MKL is controlled by conditional compilation:

```cpp
#ifdef USE_MKL
#include <mkl_cblas.h>
// MKL-specific implementations
#endif
```

Sources:
- [src/backend/cpu/blas.cpp:12-14]()
- [src/backend/cpu/blas.cpp:171-178]()
- [src/backend/cpu/blas.cpp:300-310]()

## Usage and Performance Considerations

### When to Use the CPU Backend

The CPU backend is appropriate in several scenarios:

1. When GPU hardware is unavailable
2. For smaller workloads where GPU transfer overhead is significant
3. For algorithms that don't parallelize well on GPUs
4. For debugging or comparing results across backends

### Selecting the CPU Backend

To explicitly select the CPU backend:

```cpp
af::setBackend(AF_BACKEND_CPU);
```

### Performance Tips

1. **Batch Operations**: Use batch operations when possible to leverage MKL optimizations
2. **Memory Layout**: Ensure proper memory alignment and column-major layout for optimal performance
3. **Data Types**: Use appropriate data types - `float` and `double` typically perform best
4. **Array Sizes**: For very small arrays, CPU may outperform GPU due to reduced transfer overhead

## Integration with Other Backends

The CPU backend also serves as a fallback mechanism for other backends in certain scenarios:

```mermaid
flowchart TD
    Operation["Array Operation in\nOpenCL/CUDA Backend"]
    
    Operation --> DecisionPoint{"Is operation\nsuitable for\nGPU execution?"}
    
    DecisionPoint -->|Yes| GPUExec["Execute on GPU"]
    DecisionPoint -->|No| CPUFallback["Fall back to CPU implementation"]
    
    subgraph "CPU Backend"
        CPUFallback --> CPUOperation["Execute operation\non CPU"]
        CPUOperation --> TransferBack["Transfer results\nback to GPU memory"]
    end
    
    TransferBack --> Result["Return result\nto original backend"]
```

The OpenCL backend, for example, can offload certain operations to the CPU backend for better performance:

```cpp
// In OpenCL backend
if (OpenCLCPUOffload(false) && 
    static_cast<af_dtype>(dtype_traits<Ti>::af_type) != f16) {
    gemm_fallback(out, optLhs, optRhs, alpha, lhs, rhs, beta);
    return;
}
```

Sources:
- [src/backend/opencl/blas.cpp:69-76]()
- [src/backend/opencl/blas.cpp:52-55]()

## Summary

The CPU backend provides a complete implementation of ArrayFire's computational capabilities on CPU hardware. It leverages optimized libraries like MKL when available and provides fallback paths for other backends. With its efficient implementation of BLAS operations and support for various data types and batch processing, it serves as both a standalone computation backend and a critical component in the overall ArrayFire system.

---

# Page: CUDA Backend

# CUDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/backend/common/jit/BufferNodeBase.hpp](src/backend/common/jit/BufferNodeBase.hpp)
- [src/backend/common/jit/NaryNode.hpp](src/backend/common/jit/NaryNode.hpp)
- [src/backend/common/jit/Node.cpp](src/backend/common/jit/Node.cpp)
- [src/backend/common/jit/Node.hpp](src/backend/common/jit/Node.hpp)
- [src/backend/common/jit/ScalarNode.hpp](src/backend/common/jit/ScalarNode.hpp)
- [src/backend/common/jit/ShiftNodeBase.hpp](src/backend/common/jit/ShiftNodeBase.hpp)
- [src/backend/cpu/jit/BinaryNode.hpp](src/backend/cpu/jit/BinaryNode.hpp)
- [src/backend/cpu/jit/BufferNode.hpp](src/backend/cpu/jit/BufferNode.hpp)
- [src/backend/cpu/jit/Node.hpp](src/backend/cpu/jit/Node.hpp)
- [src/backend/cpu/jit/ScalarNode.hpp](src/backend/cpu/jit/ScalarNode.hpp)
- [src/backend/cpu/jit/UnaryNode.hpp](src/backend/cpu/jit/UnaryNode.hpp)
- [src/backend/cuda/jit.cpp](src/backend/cuda/jit.cpp)
- [src/backend/opencl/jit.cpp](src/backend/opencl/jit.cpp)

</details>



This document describes the CUDA backend implementation in ArrayFire, which provides GPU acceleration for ArrayFire operations using NVIDIA CUDA technology. The CUDA backend enables efficient execution of array operations on NVIDIA GPUs by leveraging JIT (Just-In-Time) compilation, CUDA kernel generation, and NVIDIA's CUDA libraries.

For information about other backends, see [CPU Backend](#5.1), [OpenCL Backend](#5.3), or [OneAPI Backend](#5.4).

## 1. Overview and Architecture

The CUDA backend is one of the four computational backends in ArrayFire (along with CPU, OpenCL, and OneAPI). It translates ArrayFire operations into optimized CUDA kernels that execute on NVIDIA GPUs, providing significant performance benefits for computationally intensive workloads.

```mermaid
flowchart TB
    subgraph "ArrayFire CUDA Backend System"
        direction LR
        API["ArrayFire API"] --> Backend["Backend Manager"]
        Backend --> CUDA["CUDA Backend"]
        
        subgraph "CUDA Backend Components"
            CUDADevMgr["CUDA Device Manager"]
            CUDAMemMgr["CUDA Memory Manager"]
            CUDAJit["CUDA JIT Engine"]
            CUDAArray["CUDA Array Implementation"]
            CUDAKernels["CUDA Kernels"]
        end
        
        CUDA --> CUDADevMgr
        CUDA --> CUDAMemMgr
        CUDA --> CUDAJit
        CUDA --> CUDAArray
        CUDA --> CUDAKernels
        
        CUDADevMgr --> NVGPUs["NVIDIA GPUs"]
        CUDAJit --> NVRTC["NVIDIA NVRTC"]
        CUDAKernels --> CUDALibs["CUDA Libraries"]
        
        CUDALibs --> cuBLAS["cuBLAS"]
        CUDALibs --> cuFFT["cuFFT"]
        CUDALibs --> cuSolver["cuSolver"]
        CUDALibs --> cuDNN["cuDNN"]
    end
```

Sources: [src/backend/cuda/jit.cpp:10-38]()

## 2. JIT Compilation System

The CUDA backend uses Just-In-Time compilation to generate and optimize CUDA kernels for ArrayFire operations. The JIT system represents computations as a tree of operations, which are then compiled into optimized CUDA code at runtime.

### 2.1 Node Types

The JIT system is built around a node-based representation of operations:

```mermaid
classDiagram
    class Node {
        +m_children: Node_ptr[kMaxChildren]
        +m_type: af::dtype
        +m_height: int
        +m_node_type: kNodeType
        +getNodesMap()
        +genKerName()
        +genParams()
        +genOffsets()
        +genFuncs()
        +setArgs()
    }
    
    class BufferNode {
        +m_data: DataType
        +m_param: ParamType
        +m_bytes: unsigned
        +m_linear_buffer: bool
        +setData()
        +getDataPointer()
    }
    
    class ScalarNode {
        +m_val: T
    }
    
    class NaryNode {
        +m_num_children: int
        +m_op_str: const char*
        +m_op: af_op_t
    }
    
    class BinaryNode {
        +m_op: BinOp
    }
    
    class UnaryNode {
        +m_op: UnOp
    }
    
    class ShiftNode {
        +m_buffer_node: BufferNode
        +m_shifts: int[4]
    }
    
    Node <|-- BufferNode
    Node <|-- ScalarNode
    Node <|-- NaryNode
    NaryNode <|-- BinaryNode
    NaryNode <|-- UnaryNode
    Node <|-- ShiftNode
```

Sources: 
- [src/backend/common/jit/Node.hpp:127-323]()
- [src/backend/common/jit/BufferNodeBase.hpp:23-122]()
- [src/backend/common/jit/ScalarNode.hpp:22-94]()
- [src/backend/common/jit/NaryNode.hpp:27-101]()
- [src/backend/common/jit/ShiftNodeBase.hpp:26-126]()
- [src/backend/cpu/jit/BinaryNode.hpp:25-94]()
- [src/backend/cpu/jit/UnaryNode.hpp:29-72]()

### 2.2 Kernel Generation Process

The CUDA backend generates kernels by traversing the operation tree and generating corresponding CUDA code:

```mermaid
flowchart TD
    subgraph "CUDA Kernel Generation"
        JITTree["JIT Expression Tree"] --> NodeTraversal["Node Traversal"]
        NodeTraversal --> CodeGen["Code Generation"]
        CodeGen --> CUDASource["CUDA Source Code"]
        CUDASource --> KernelName["Kernel Name Generation"]
        
        KernelName --> CacheCheck{"Kernel\nCached?"}
        CacheCheck -->|"Yes"| FetchKernel["Fetch Cached Kernel"]
        CacheCheck -->|"No"| Compilation["NVRTC Compilation"]
        
        Compilation --> KernelCache["Cache Compiled Kernel"]
        KernelCache --> KernelExec["Kernel Execution"]
        FetchKernel --> KernelExec
    end
```

Sources: 
- [src/backend/cuda/jit.cpp:67-318]() 
- [src/backend/cuda/jit.cpp:320-347]()

## 3. Key Classes and Functions

### 3.1 Core Functions

The CUDA backend's JIT system is centered around several key functions:

| Function | Description |
|----------|-------------|
| `getKernelString` | Generates CUDA kernel source code from operation nodes |
| `getKernel` | Compiles kernel code or retrieves from cache |
| `evalNodes` | Evaluates a set of nodes by executing the generated kernel |
| `getFuncName` | Creates a unique name for a kernel based on the operation tree |

Sources: 
- [src/backend/cuda/jit.cpp:67-318]()
- [src/backend/cuda/jit.cpp:320-347]()
- [src/backend/cuda/jit.cpp:349-546]()
- [src/backend/common/jit/Node.cpp:44-73]()

### 3.2 Kernel Execution Flow

The diagram below illustrates the flow of execution in the CUDA backend:

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant AF as "ArrayFire API"
    participant CUDABackend as "CUDA Backend"
    participant JITEngine as "JIT Engine"
    participant NVRTC as "NVRTC Compiler"
    participant GPU as "NVIDIA GPU"
    
    App->>AF: Call array operation
    AF->>CUDABackend: Request operation execution
    CUDABackend->>JITEngine: Build operation tree
    
    alt Kernel not cached
        JITEngine->>JITEngine: Generate CUDA code
        JITEngine->>NVRTC: Compile kernel
        NVRTC-->>JITEngine: Return compiled kernel
        JITEngine->>JITEngine: Cache kernel
    else Kernel cached
        JITEngine->>JITEngine: Retrieve from cache
    end
    
    JITEngine->>GPU: Set kernel arguments
    JITEngine->>GPU: Launch kernel
    GPU-->>CUDABackend: Return results
    CUDABackend-->>AF: Return array
    AF-->>App: Return result
```

Sources: 
- [src/backend/cuda/jit.cpp:349-546]()

## 4. Optimizations

The CUDA backend implements several optimizations to maximize performance:

### 4.1 Kernel Caching

Compiled kernels are cached using a hash based on the function name, which is derived from the operation tree. This avoids recompilation of frequently used kernels.

```mermaid
flowchart LR
    subgraph "Kernel Caching System"
        Operation["Array Operation"] --> Hash["Deterministic Hash"]
        Hash --> CacheLookup{"Cache\nLookup"}
        CacheLookup -->|"Hit"| CachedKernel["Cached Kernel"]
        CacheLookup -->|"Miss"| CompileKernel["Compile Kernel"]
        CompileKernel --> SaveKernel["Save to Cache"]
        SaveKernel --> NewKernel["New Kernel"]
    end
```

Sources: 
- [src/backend/cuda/jit.cpp:320-347]()

### 4.2 JIT Fusion

Multiple operations are fused into a single kernel to reduce memory bandwidth requirements and kernel launch overhead:

1. Operation nodes form a tree structure
2. The tree is evaluated lazily until an actual result is needed
3. When evaluation occurs, the entire tree is compiled into a single kernel
4. This eliminates temporary buffers between operations

Sources: 
- [src/backend/common/jit/NaryNode.hpp:103-139]()

### 4.3 Linear Optimizations

The backend detects when operations can be linearized (treated as a 1D operation), which simplifies the kernel code and improves performance:

```
if (is_linear) {
    outDims[0]    = numOutElems;
    outDims[1]    = 1;
    outDims[2]    = 1;
    outDims[3]    = 1;
    outStrides[0] = 1;
    outStrides[1] = numOutElems;
    outStrides[2] = numOutElems;
    outStrides[3] = numOutElems;
    ndims         = 1;
}
```

Sources: 
- [src/backend/cuda/jit.cpp:420-429]()

## 5. CUDA Libraries Integration

The CUDA backend leverages NVIDIA's optimized libraries for high-performance implementations of common operations:

| Library | Purpose |
|---------|---------|
| cuBLAS | Basic Linear Algebra Subprograms |
| cuFFT | Fast Fourier Transforms |
| cuSolver | Linear algebra solver functions |
| cuDNN | Deep Neural Network operations |

When operations map directly to these library functions, the CUDA backend uses them instead of generating custom kernels, providing the best possible performance.

Sources: This information is derived from the overall architecture diagrams provided.

## 6. Device Management

The CUDA backend includes a device manager that handles:

1. GPU device discovery and selection
2. Memory allocation and management
3. Stream management for concurrent execution
4. Device properties querying

Applications can select specific CUDA devices using the ArrayFire API, and the CUDA backend will manage execution on those devices.

```mermaid
flowchart LR
    subgraph "CUDA Device Management"
        DeviceMgr["CUDA Device Manager"] --> DeviceDiscovery["Device Discovery"]
        DeviceMgr --> DeviceSelection["Device Selection"]
        DeviceMgr --> StreamMgmt["Stream Management"]
        DeviceMgr --> MemoryMgmt["Memory Management"]
        
        DeviceDiscovery --> GPUList["List of Available GPUs"]
        DeviceSelection --> ActiveDevice["Active CUDA Device"]
        StreamMgmt --> Streams["CUDA Streams"]
        MemoryMgmt --> DeviceMemory["GPU Memory Pools"]
    end
```

Sources: 
- [src/backend/cuda/jit.cpp:20-21]()
- [src/backend/cuda/jit.cpp:333]() (References to device management via `getActiveDeviceId()`)
- [src/backend/cuda/jit.cpp:523-524]() (References to `getActiveStream()`)

## 7. Limitations

The CUDA backend has a few limitations to be aware of:

1. Only works on NVIDIA GPUs with CUDA support
2. Requires compatible NVIDIA drivers
3. Memory usage is limited by GPU VRAM capacity
4. Kernel compilation can introduce latency in some cases
5. Performance may vary depending on GPU architecture

For systems without NVIDIA GPUs, see the [OpenCL Backend](#5.3) or [CPU Backend](#5.1) documentation.

---

# Page: OpenCL Backend

# OpenCL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/backend/common/jit/BufferNodeBase.hpp](src/backend/common/jit/BufferNodeBase.hpp)
- [src/backend/common/jit/NaryNode.hpp](src/backend/common/jit/NaryNode.hpp)
- [src/backend/common/jit/Node.cpp](src/backend/common/jit/Node.cpp)
- [src/backend/common/jit/Node.hpp](src/backend/common/jit/Node.hpp)
- [src/backend/common/jit/ScalarNode.hpp](src/backend/common/jit/ScalarNode.hpp)
- [src/backend/common/jit/ShiftNodeBase.hpp](src/backend/common/jit/ShiftNodeBase.hpp)
- [src/backend/cpu/jit/BinaryNode.hpp](src/backend/cpu/jit/BinaryNode.hpp)
- [src/backend/cpu/jit/BufferNode.hpp](src/backend/cpu/jit/BufferNode.hpp)
- [src/backend/cpu/jit/Node.hpp](src/backend/cpu/jit/Node.hpp)
- [src/backend/cpu/jit/ScalarNode.hpp](src/backend/cpu/jit/ScalarNode.hpp)
- [src/backend/cpu/jit/UnaryNode.hpp](src/backend/cpu/jit/UnaryNode.hpp)
- [src/backend/cuda/jit.cpp](src/backend/cuda/jit.cpp)
- [src/backend/opencl/jit.cpp](src/backend/opencl/jit.cpp)

</details>



This page documents the OpenCL backend in ArrayFire, which provides GPU acceleration via the OpenCL standard. The OpenCL backend enables ArrayFire to run on a wide variety of hardware including GPUs from different vendors (AMD, NVIDIA, Intel), CPUs, and other accelerators that support OpenCL.

For information about the CUDA backend specifically for NVIDIA GPUs, see [CUDA Backend](#5.2). For general backend architecture information, see [Backend System](#2.1).

## 1. Overview

The OpenCL backend translates ArrayFire operations into optimized OpenCL kernels that execute on compatible devices. It implements the same functionality as other backends (CPU, CUDA, OneAPI) but uses OpenCL's programming model and runtime.

Key responsibilities of the OpenCL backend include:

- Managing OpenCL contexts, devices, and command queues
- Just-in-time (JIT) compilation of kernels from operation trees
- Memory management between host and device
- Execution scheduling and synchronization
- Implementation of all ArrayFire operations using OpenCL

Sources: [src/backend/opencl/jit.cpp:61-70]()

## 2. Architecture

The OpenCL backend follows the same architectural patterns as other ArrayFire backends while implementing OpenCL-specific functionality.

```mermaid
flowchart TD
    subgraph "ArrayFire API Layer"
        API["af::array API"]
        C_API["C API (af_array)"]
    end

    subgraph "Backend Selection"
        API --> UB["Unified Backend"]
        C_API --> UB
        UB --> |"Dynamic Loading"| BM["Backend Manager"]
        BM --> OCL["OpenCL Backend (libafopencl)"]
    end

    subgraph "OpenCL Backend Components"
        OCL --> DM["Device Manager"]
        OCL --> MM["Memory Manager"]
        OCL --> JIT["JIT Compilation"]
        OCL --> K["Kernels"]
    end

    subgraph "OpenCL Runtime"
        DM --> |"Manages"| P["OpenCL Platforms"]
        MM --> |"Allocates"| CB["OpenCL Buffers"]
        JIT --> |"Compiles"| KC["OpenCL Kernels"]
        K --> |"Executes"| Q["Command Queues"]
        
        P --- D["Devices (GPUs/CPUs)"]
        Q --> D
        CB --> D
        KC --> D
    end

    subgraph "Libraries"
        L["OpenCL Libraries"]
        L --- clBLAS["clBLAS/CLBlast"]
        L --- clFFT["clFFT"]
        L --> D
    end
```

Sources: [src/backend/opencl/jit.cpp:272-307]()

### 2.1 Device Management

The OpenCL backend manages devices through the device manager system. It discovers available OpenCL platforms and devices, creates contexts, and manages command queues for execution.

Key functionalities:
- Platform and device discovery
- Context creation and management
- Command queue management
- Device properties and capabilities query

### 2.2 Memory Model

OpenCL backend implements ArrayFire's memory model using OpenCL buffers:

- Memory is managed as OpenCL buffer objects
- Lazy evaluation defers memory transfers until necessary
- Automatic memory management with reference counting
- Just-in-time memory allocation

## 3. JIT Compilation System

The OpenCL backend's JIT compilation system dynamically generates, compiles, and executes OpenCL kernels at runtime based on operation trees.

```mermaid
flowchart TD
    OP["Array Operation"] --> |"Creates"| NT["Node Tree"]
    NT --> |"evalNodes()"| KC["Kernel Creation"]
    
    subgraph "Kernel Generation"
        KC --> NS["Node Structure Analysis"]
        NS --> |"getKernelString()"| CG["Code Generation"]
        CG --> |"getFuncName()"| CH["Kernel Name/Hash"]
        CH --> |"findModule()"| CC["Check Cache"]
        CC --> |"Cache Miss"| KS["OpenCL Source Code"]
        CC --> |"Cache Hit"| EK["Existing Kernel"]
    end
    
    KS --> |"OpenCL Runtime Compilation"| BK["Binary Kernel"]
    BK --> |"Store in Cache"| KC2["Kernel Cache"]
    EK --> KE["Kernel Execution"]
    BK --> KE
    
    KE --> |"enqueueNDRangeKernel()"| RES["Result"]
```

Sources: [src/backend/opencl/jit.cpp:65-270](), [src/backend/opencl/jit.cpp:272-307]()

### 3.1 Node System

The JIT compilation system uses a tree of nodes to represent operations:

```mermaid
classDiagram
    class Node {
        +m_children
        +m_type
        +m_height
        +m_node_type
        +genKerName()
        +genParams()
        +genOffsets()
        +genFuncs()
        +setArgs()
    }
    
    class BufferNode {
        +m_data
        +m_param
    }
    
    class ScalarNode {
        +m_val
    }
    
    class NaryNode {
        +m_op_str
        +m_op
    }
    
    class ShiftNode {
        +m_buffer_node
        +m_shifts
    }
    
    Node <|-- BufferNode
    Node <|-- ScalarNode
    Node <|-- NaryNode
    Node <|-- ShiftNode
```

Sources: [src/backend/common/jit/Node.hpp:128-323](), [src/backend/common/jit/BufferNodeBase.hpp:23-122](), [src/backend/common/jit/ScalarNode.hpp:22-94](), [src/backend/common/jit/NaryNode.hpp:27-101](), [src/backend/common/jit/ShiftNodeBase.hpp:26-127]()

Key node types:
- **BufferNode**: Represents array data in device memory
- **ScalarNode**: Represents constant values
- **NaryNode**: Represents operations (binary, unary) on other nodes
- **ShiftNode**: Represents shifted access to a buffer (for indexing operations)

### 3.2 Kernel Generation Process

The OpenCL backend generates kernel code through these steps:

1. Create a tree of nodes representing the computation
2. Traverse the tree to generate kernel parameters, offsets, and operations
3. Generate a unique kernel name based on the operation tree
4. Check if the kernel is already in cache
5. If not cached, generate full kernel source code
6. Compile the kernel using OpenCL runtime
7. Cache the compiled kernel for future use
8. Set kernel arguments and execute

This process enables efficient execution of complex array operations by fusing multiple operations into a single kernel.

Sources: [src/backend/opencl/jit.cpp:65-270]()

### 3.3 Code Generation

The kernel code generation process:

1. **Parameter Generation**: Each node generates its required parameters
2. **Offset Calculation**: Nodes generate code to calculate memory offsets
3. **Operation Code**: Nodes generate the actual operation code
4. **Kernel Structure**: The framework adds loops and indexing logic

Example of generated kernel structure:

```
__kernel void kernel_name(
    // Input parameters
    // Output parameters
    KParam oInfo
) {
    // Index calculation
    // Memory offset calculations
    
    // Operation code from nodes
    
    // Store results
}
```

Sources: [src/backend/opencl/jit.cpp:72-184](), [src/backend/opencl/jit.cpp:222-247]()

## 4. Memory Management

The OpenCL backend manages memory through buffer objects that are allocated on the device:

```mermaid
flowchart TD
    AA["af::array"] --> |"Create"| AR["Array<T>"]
    AR --> |"Allocate"| BN["BufferNode"]
    
    subgraph "Memory Management"
        BN --> |"setData()"| DD["Device Data"]
        DD --> |"Manages"| MB["Memory Buffer"]
        MB <--> |"Read/Write"| HM["Host Memory"]
    end
    
    subgraph "JIT System"
        AR --> |"Create"| NT["Node Tree"]
        NT --> |"Includes"| BN
        NT --> |"Evaluate"| K["OpenCL Kernel"]
        K --> |"Access"| MB
    end
```

Sources: [src/backend/common/jit/BufferNodeBase.hpp:23-122]()

Key aspects of memory management:
- Lazy allocation of device memory
- Reference counting for automatic cleanup
- Data transfer only when necessary
- Support for different memory layouts (strided, linear)

## 5. Execution Model

The OpenCL backend follows this execution flow:

```mermaid
flowchart TD
    AF_OP["af::array operation"] --> |"Create"| NT["Node Tree"]
    NT --> |"Deferred until needed"| EV["Evaluation"]
    
    subgraph "evalNodes Function"
        EV --> AN["Analyze Nodes"]
        AN --> |"Generate"| KS["Kernel String"]
        KS --> |"Compile"| CK["Compiled Kernel"]
        CK --> SA["Set Arguments"]
        SA --> |"enqueueNDRangeKernel"| KE["Kernel Execution"]
    end
    
    KE --> |"Write to"| OA["Output Arrays"]
```

Sources: [src/backend/opencl/jit.cpp:309-496]()

### 5.1 Thread Management

The OpenCL backend determines the optimal work distribution based on:
- Output array dimensions
- Operation complexity
- Device characteristics

Work is distributed using:
- Global work size (total threads)
- Local work size (work-group size)
- Multiple dimensions for multi-dimensional operations

Sources: [src/backend/opencl/jit.cpp:451-453](), [src/backend/opencl/jit.cpp:483]()

## 6. Runtime Optimizations

The OpenCL backend implements several optimizations:

1. **Kernel Caching**: Compiled kernels are cached to avoid recompilation
2. **Operation Fusion**: Multiple operations are fused into a single kernel
3. **JIT Tree Analysis**: Optimizes execution by analyzing operation trees
4. **Dynamic Thread Distribution**: Adjusts workload based on device capabilities
5. **Specialized Kernels**: Linear vs. strided memory access patterns

Sources: [src/backend/opencl/jit.cpp:282-306]()

## 7. Hardware Support

The OpenCL backend supports a wide range of hardware:

- AMD GPUs
- NVIDIA GPUs
- Intel GPUs and CPUs
- ARM Mali GPUs
- Qualcomm Adreno GPUs
- Other OpenCL-compatible accelerators

Conditional compilation flags ensure compatibility with different hardware features:

```cpp
if (isDoubleSupported(device)) {
    options.emplace_back(DefineKey(USE_DOUBLE));
}
if (isHalfSupported(device)) {
    options.emplace_back(DefineKey(USE_HALF));
}
```

Sources: [src/backend/opencl/jit.cpp:296-301]()

## 8. Integration with External Libraries

The OpenCL backend can integrate with optimized OpenCL libraries:

- **clBLAS/CLBlast**: For accelerated BLAS operations
- **clFFT**: For accelerated FFT operations

These libraries provide highly optimized implementations of common operations for better performance on specific hardware.

Sources: [src/backend/opencl/jit.cpp:61-63]()

## 9. Conclusion

The OpenCL backend provides a flexible, hardware-agnostic implementation of ArrayFire's functionality, enabling high-performance computing across a wide range of devices. Its JIT compilation system dynamically generates optimized kernels based on the specific operations, delivering efficient execution while maintaining the simplicity of ArrayFire's array-based programming model.

---

# Page: OneAPI Backend

# OneAPI Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/backend/oneapi/CMakeLists.txt](src/backend/oneapi/CMakeLists.txt)
- [src/backend/oneapi/kernel/mean.hpp](src/backend/oneapi/kernel/mean.hpp)
- [src/backend/oneapi/kernel/reduce.hpp](src/backend/oneapi/kernel/reduce.hpp)
- [src/backend/oneapi/kernel/reduce_all.hpp](src/backend/oneapi/kernel/reduce_all.hpp)
- [src/backend/oneapi/kernel/reduce_dim.hpp](src/backend/oneapi/kernel/reduce_dim.hpp)
- [src/backend/oneapi/kernel/reduce_first.hpp](src/backend/oneapi/kernel/reduce_first.hpp)
- [src/backend/oneapi/kernel/scan_dim.hpp](src/backend/oneapi/kernel/scan_dim.hpp)
- [src/backend/oneapi/kernel/scan_first.hpp](src/backend/oneapi/kernel/scan_first.hpp)
- [src/backend/oneapi/kernel/where.hpp](src/backend/oneapi/kernel/where.hpp)
- [src/backend/oneapi/scan.cpp](src/backend/oneapi/scan.cpp)
- [src/backend/oneapi/where.cpp](src/backend/oneapi/where.cpp)

</details>



This page documents the OneAPI backend in ArrayFire, which enables ArrayFire applications to execute computations on Intel GPUs, CPUs, and FPGAs using Intel's oneAPI ecosystem and SYCL programming model. For information about other backends like CUDA or OpenCL, see their respective documentation pages ([CUDA Backend](#5.2) and [OpenCL Backend](#5.3)).

## Overview

The OneAPI backend leverages Intel's SYCL implementation to provide a unified programming model for heterogeneous computing. It enables ArrayFire to execute computation kernels on Intel hardware accelerators, including:

- Intel CPUs
- Intel Xe GPUs 
- Intel FPGAs (in theory, not extensively tested)

This backend joins ArrayFire's existing CPU, CUDA, and OpenCL backends to provide users with additional hardware acceleration options without changing their application code.

### Key Features

- Compatible with Intel's oneAPI toolchain and DPC++ compiler
- Leverages Intel MKL for accelerated math operations via SYCL interfaces
- Supports the same array operations as other ArrayFire backends
- Integrates with ArrayFire's JIT compilation system

Sources: [src/backend/oneapi/CMakeLists.txt:8-10](), [src/backend/oneapi/CMakeLists.txt:363-364]()

## Architecture

The OneAPI backend implements ArrayFire's backend interface using SYCL/DPC++ as its programming model. It maintains the same structure as other ArrayFire backends while providing implementations specific to Intel hardware.

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "ArrayFire API"
        AF_API["af::array / API Functions"]
    end

    subgraph "Backend System"
        BackendMgr["Backend Manager"]
        AFSymMgr["AFSymbolManager"]
    end

    subgraph "OneAPI Backend"
        OneAPILib["libafoneapi"]
        DevMgr["oneapi::device_manager"]
        Array["oneapi::Array<T>"]
        JIT["oneapi::JIT"]
        Kernels["SYCL Kernels"]
    end

    subgraph "Hardware Layer"
        SYCL["SYCL Runtime"]
        MKL["MKL SYCL Library"]
        IntelGPU["Intel GPU"]
        IntelCPU["Intel CPU"]
        IntelFPGA["Intel FPGA"]
    end

    AF_API --> BackendMgr
    BackendMgr --> AFSymMgr
    AFSymMgr --> OneAPILib

    OneAPILib --> DevMgr
    OneAPILib --> Array
    OneAPILib --> JIT
    OneAPILib --> Kernels

    DevMgr --> SYCL
    JIT --> SYCL
    Kernels --> SYCL
    Array --> SYCL
    
    SYCL --> IntelGPU
    SYCL --> IntelCPU
    SYCL --> IntelFPGA
    SYCL --> MKL
```

Sources: [src/backend/oneapi/CMakeLists.txt:16-212](), [src/backend/oneapi/CMakeLists.txt:363-364]()

## Core Components

The OneAPI backend consists of several key components that implement ArrayFire's functionality:

### Device Management

The device manager initializes and manages the OneAPI devices, including device selection, queue creation, and device properties detection.

Sources: [src/backend/oneapi/CMakeLists.txt:55-56](), [src/backend/oneapi/CMakeLists.txt:134-135]()

### Memory Management

Handles allocation and deallocation of memory on OneAPI devices, including memory transfers between host and device.

Sources: [src/backend/oneapi/CMakeLists.txt:122-123]()

### Array Implementation

Implements the core Array data structure for the OneAPI backend, which manages device-side memory and metadata.

Sources: [src/backend/oneapi/CMakeLists.txt:17-18]()

### Kernel System

The OneAPI backend implements its computational kernels using SYCL parallel primitives. These kernels include:

```mermaid
flowchart TD
    subgraph "OneAPI Kernel System"
        direction LR
        KernelBase["SYCL Kernel Base"]
        
        subgraph "Reduction Kernels"
            ReduceFirst["reduce_first.hpp"]
            ReduceDim["reduce_dim.hpp"]
            ReduceAll["reduce_all.hpp"]
            Mean["mean.hpp"]
        end
        
        subgraph "Scan Kernels"
            ScanFirst["scan_first.hpp"]
            ScanDim["scan_dim.hpp"]
        end
        
        subgraph "Search Kernels"
            Where["where.hpp"]
        end
        
        subgraph "Other Kernels"
            BLAS["blas.hpp"]
            FFT["fft.hpp"]
            Image["image.hpp"]
            Random["random_engine.hpp"]
        end
        
        KernelBase --> ReduceFirst
        KernelBase --> ReduceDim
        KernelBase --> ReduceAll
        KernelBase --> Mean
        KernelBase --> ScanFirst
        KernelBase --> ScanDim
        KernelBase --> Where
        KernelBase --> BLAS
        KernelBase --> FFT
        KernelBase --> Image
        KernelBase --> Random
    end
```

Sources: [src/backend/oneapi/kernel/reduce.hpp:36-67](), [src/backend/oneapi/kernel/scan_first.hpp:27-247](), [src/backend/oneapi/kernel/scan_dim.hpp:27-342](), [src/backend/oneapi/kernel/where.hpp:32-187]()

### SYCL Kernel Structure

The typical structure of a SYCL kernel in the OneAPI backend follows this pattern:

```mermaid
flowchart LR
    subgraph "Kernel Execution Flow"
        API["API Function Call"] --> Backend["Backend Dispatch"]
        Backend --> KernelLauncher["Kernel Launcher Function"]
        KernelLauncher --> SYCLSubmit["Queue.submit()"]
        SYCLSubmit --> KernelClass["Kernel Class"]
        SYCLSubmit --> Accessors["SYCL Accessors"]
        SYCLSubmit --> LocalMem["Local Memory"]
        KernelClass --> ParallelFor["h.parallel_for()"]
        Accessors --> ParallelFor
        LocalMem --> ParallelFor
        ParallelFor --> Execution["Kernel Execution"]
        Execution --> Result["Result Data"]
    end
```

Sources: [src/backend/oneapi/kernel/reduce_first.hpp:143-193](), [src/backend/oneapi/kernel/reduce_dim.hpp:138-183](), [src/backend/oneapi/kernel/scan_first.hpp:197-225]()

## Kernel Implementation Examples

The OneAPI backend implements various computational kernels using SYCL. Here are some examples of key kernel patterns:

### Reduction Kernels

Reduction kernels (like sum, min, max) operate by reducing an array along a specified dimension. The implementation typically involves:

1. Each thread processes a portion of the input array
2. Results are combined in shared memory
3. A tree-based reduction is performed in shared memory
4. Final results are written to the output array

For large inputs, multiple passes might be needed, with intermediate results stored between passes.

Example kernel flow:

```mermaid
sequenceDiagram
    participant App as Application
    participant APILayer as ArrayFire API
    participant DispatchLayer as Backend Dispatcher
    participant OneAPIBackend as OneAPI Backend
    participant Launcher as Kernel Launcher
    participant KernelExec as SYCL Kernel

    App->>APILayer: af::sum(array, dim)
    APILayer->>DispatchLayer: Dispatch to active backend
    DispatchLayer->>OneAPIBackend: sum()
    OneAPIBackend->>Launcher: reduce_dim_launcher()
    Launcher->>KernelExec: Queue submission
    KernelExec->>KernelExec: Parallel execution
    KernelExec->>KernelExec: Shared memory reduction
    KernelExec->>OneAPIBackend: Final results
    OneAPIBackend->>APILayer: Return reduced array
    APILayer->>App: Return result
```

Sources: [src/backend/oneapi/kernel/reduce_first.hpp:37-142](), [src/backend/oneapi/kernel/reduce_dim.hpp:34-136](), [src/backend/oneapi/kernel/reduce_all.hpp:41-233]()

### Scan Kernels

Scan kernels (like cumulative sum) perform a running calculation along a dimension. The implementation typically involves:

1. Each thread block processes a portion of the input array
2. A two-pass scan is performed within each thread block
3. Block-level results are then combined in a second kernel launch
4. A final scan pass is performed if needed

Example from scan_first.hpp:

```mermaid
flowchart TD
    subgraph "Scan First Implementation"
        Input["Input Array"] --> LaunchKernel["scan_first_launcher()"]
        LaunchKernel --> BlockScan["Block-level Scan"]
        BlockScan --> CheckComplete{"Single Pass?"}
        CheckComplete -->|Yes| Output["Output Array"]
        CheckComplete -->|No| TempResult["Intermediate Results"]
        TempResult --> ScanTemp["Scan Intermediate"]
        ScanTemp --> Broadcast["Broadcast Results"]
        Broadcast --> Output
    end
```

Sources: [src/backend/oneapi/kernel/scan_first.hpp:27-288](), [src/backend/oneapi/kernel/scan_dim.hpp:27-337]()

## Device Targeting and Optimization

The OneAPI backend implements device-specific optimizations for different hardware targets:

```cpp
template<typename Ti, typename To, af_op_t op>
void reduce(Param<To> out, Param<Ti> in, int dim, bool change_nan,
            double nanval) {
    if (getQueue().get_device().is_cpu()) {
        reduce_cpu_dispatch<Ti, To, op>(out, in, dim, change_nan, nanval);
    } else if (getQueue().get_device().is_gpu()) {
        reduce_gpu_dispatch<Ti, To, op>(out, in, dim, change_nan, nanval);
    } else {
        reduce_default_dispatch<Ti, To, op>(out, in, dim, change_nan, nanval);
    }
}
```

Sources: [src/backend/oneapi/kernel/reduce.hpp:69-80]()

### Performance Considerations

The OneAPI backend employs several techniques to improve performance:

1. **Thread Configuration Optimization**: Thread configurations (block size, grid size) are adjusted based on the problem size and hardware capabilities
2. **Memory Access Patterns**: Kernels are designed to optimize memory access patterns for better performance
3. **Device-Specific Dispatch**: Different kernel implementations are used for CPU versus GPU devices
4. **Shared Memory Usage**: Intensive use of SYCL local accessors (shared memory) to reduce global memory access

Sources: [src/backend/oneapi/kernel/reduce_first.hpp:198-229](), [src/backend/oneapi/kernel/reduce_dim.hpp:186-224]()

## Build Integration

The OneAPI backend integrates with ArrayFire's build system through CMake:

```cmake
if(AF_BUILD_ONEAPI)
    enable_language(SYCL)
endif()
```

The build configuration includes:

| Setting | Value | Purpose |
|---------|-------|---------|
| Language | SYCL | Enable SYCL compilation support |
| SYCL Standard | 2020 | Use SYCL 2020 standard |
| Dependencies | OpenCL, MKL | Required libraries |
| Compiler Flags | -fno-sycl-id-queries-fit-in-int | SYCL-specific compiler flags |

Sources: [src/backend/oneapi/CMakeLists.txt:8-10](), [src/backend/oneapi/CMakeLists.txt:327-344](), [src/backend/oneapi/CMakeLists.txt:349-364]()

## Supported Operations

The OneAPI backend supports the same operations as other ArrayFire backends:

| Category | Operations | Implementation Files |
|----------|------------|----------------------|
| Arithmetic | Basic math, complex operations | math.hpp, complex.hpp |
| Linear Algebra | BLAS, Solvers | blas.hpp, solve.hpp |
| Signal Processing | FFT, Convolution | fft.hpp, convolve.hpp |
| Image Processing | Filters, Transformations | image.hpp, transform.hpp |
| Data Manipulation | Indexing, Transpose | index.hpp, transpose.hpp |
| Reductions | Sum, Mean, Min, Max | reduce.hpp, mean.hpp |
| Statistics | Mean, Variance | mean.hpp |
| Random | Random number generation | random_engine.hpp |

Sources: [src/backend/oneapi/CMakeLists.txt:16-212]()

## Comparison with Other Backends

While the OneAPI backend shares the same architecture as other ArrayFire backends, it has unique characteristics:

1. Targets Intel hardware ecosystem (CPUs, GPUs, FPGAs)
2. Uses SYCL/DPC++ as its programming model
3. Leverages Intel's MKL library for optimized math operations
4. Relatively newer backend compared to CPU, CUDA, and OpenCL

The OneAPI backend makes ArrayFire more accessible for users with Intel hardware, particularly those with Intel GPUs who may not have access to NVIDIA hardware for CUDA acceleration.

Sources: [src/backend/oneapi/CMakeLists.txt:338-344](), [src/backend/oneapi/CMakeLists.txt:363]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md)
- [README.md](README.md)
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
- [examples/unified/basic.cpp](examples/unified/basic.cpp)
- [include/af/compatible.h](include/af/compatible.h)
- [src/api/c/gaussian_kernel.cpp](src/api/c/gaussian_kernel.cpp)
- [src/api/c/reduce.cpp](src/api/c/reduce.cpp)
- [src/api/cpp/gaussian_kernel.cpp](src/api/cpp/gaussian_kernel.cpp)
- [src/api/cpp/reduce.cpp](src/api/cpp/reduce.cpp)
- [src/backend/cpu/ireduce.cpp](src/backend/cpu/ireduce.cpp)
- [src/backend/cpu/ireduce.hpp](src/backend/cpu/ireduce.hpp)
- [src/backend/cuda/ireduce.cpp](src/backend/cuda/ireduce.cpp)
- [src/backend/cuda/ireduce.hpp](src/backend/cuda/ireduce.hpp)
- [src/backend/cuda/kernel/ireduce.cuh](src/backend/cuda/kernel/ireduce.cuh)
- [src/backend/opencl/ireduce.cpp](src/backend/opencl/ireduce.cpp)
- [src/backend/opencl/ireduce.hpp](src/backend/opencl/ireduce.hpp)
- [src/backend/opencl/kernel/iops.cl](src/backend/opencl/kernel/iops.cl)
- [src/backend/opencl/kernel/ireduce_dim.cl](src/backend/opencl/kernel/ireduce_dim.cl)
- [src/backend/opencl/kernel/ireduce_first.cl](src/backend/opencl/kernel/ireduce_first.cl)
- [test/imageio.cpp](test/imageio.cpp)
- [test/reduce.cpp](test/reduce.cpp)
- [test/testHelpers.hpp](test/testHelpers.hpp)

</details>



This page provides guidance for developers who want to work with or extend the ArrayFire library. It covers development workflows, testing, debugging, and how to add new functionality to ArrayFire.

## Development Environment Setup

Before you can contribute to ArrayFire, you'll need to set up your development environment. The following steps outline the basic setup process:

1. Clone the ArrayFire repository from GitHub:
   ```bash
   git clone https://github.com/arrayfire/arrayfire.git
   cd arrayfire
   ```

2. Install dependencies according to your operating system:
   - Linux: CMake, CUDA/OpenCL/oneAPI SDKs, and build essentials
   - Windows: Visual Studio, CMake, and CUDA/OpenCL/oneAPI SDKs
   - macOS: XCode command-line tools, CMake, and OpenCL

3. Configure the build with CMake:
   ```bash
   mkdir build
   cd build
   cmake ..
   ```

4. Build the library:
   ```bash
   cmake --build . --config Release
   ```

5. Run tests to verify your build:
   ```bash
   ctest -C Release
   ```

Sources: [README.md:134-148](), [docs/pages/using_on_linux.md:29-68]()

## Development Workflow

The ArrayFire development workflow follows a standard open-source contribution model:

```mermaid
flowchart TD
    subgraph "Development Workflow"
        A["Fork Repository"] --> B["Clone Locally"]
        B --> C["Create Branch"]
        C --> D["Make Changes"]
        D --> E["Run Tests"]
        E -->|"Failures"| D
        E -->|"Success"| F["Create Pull Request"]
        F --> G["Code Review"]
        G -->|"Changes Requested"| D
        G -->|"Approved"| H["Merge"]
    end
```

Sources: [README.md:134-154](), [test/testHelpers.hpp:241-253]()

## ArrayFire Architecture for Developers

When developing for ArrayFire, understanding its architecture is crucial. The following diagram illustrates the main components and their relationships:

```mermaid
graph TD
    subgraph "Implementation Layers"
        User["User Code"]
        CPP["C++ API Layer"]
        C["C API Layer"]
        Unified["Unified Backend"]
        BackendMgr["af::Backend Manager"]
        
        subgraph "Backends"
            CPU["CPU Backend (libafcpu)"]
            CUDA["CUDA Backend (libafcuda)"]
            OpenCL["OpenCL Backend (libafopencl)"]
            OneAPI["oneAPI Backend (libafoneapi)"]
        end
        
        subgraph "Core Components"
            Array["Array System"]
            JIT["JIT Engine"]
            Memory["Memory Manager"]
            DeviceMgr["Device Manager"]
            Testing["Testing Framework"]
            Build["Build System"]
        end
        
        User --> CPP
        User --> C
        CPP --> Unified
        C --> Unified
        Unified --> BackendMgr
        BackendMgr --> CPU
        BackendMgr --> CUDA
        BackendMgr --> OpenCL
        BackendMgr --> OneAPI
        
        CPU --> Array
        CUDA --> Array
        OpenCL --> Array
        OneAPI --> Array
        
        CPU --> JIT
        CUDA --> JIT
        OpenCL --> JIT
        OneAPI --> JIT
        
        Array --> Memory
        Array --> DeviceMgr
    end
```

### Implementation Flow for Functions

When adding new functionality to ArrayFire, code needs to be implemented at multiple layers:

```mermaid
flowchart TD
    subgraph "Function Implementation Flow"
        A["Public C++ API\nsrc/api/cpp/*.cpp"] --> B["C API\nsrc/api/c/*.cpp"]
        B --> C["Template Specialization\nsrc/api/c/*.cpp"]
        C --> D{Backend Dispatch}
        D --> E["CPU Implementation\nsrc/backend/cpu/"]
        D --> F["CUDA Implementation\nsrc/backend/cuda/"]
        D --> G["OpenCL Implementation\nsrc/backend/opencl/"]
        D --> H["oneAPI Implementation\nsrc/backend/oneapi/"]
        A --> I["Add Tests\ntest/*.cpp"]
    end
```

Sources: [src/api/c/reduce.cpp:9-228](), [src/api/cpp/reduce.cpp:1-180](), [src/backend/cpu/ireduce.cpp:1-132](), [src/backend/opencl/ireduce.cpp:1-131]()

## Testing in ArrayFire

ArrayFire uses Google Test for its testing framework. The following diagram shows the testing architecture:

```mermaid
graph TD
    subgraph "Testing System"
        Test["Test File\ntest/*.cpp"]
        TestHelpers["testHelpers.hpp"]
        Fixtures["Test Fixtures"]
        Assertions["Custom Assertions"]
        DataGen["Test Data Generation"]
        
        Test --> TestHelpers
        TestHelpers --> Fixtures
        TestHelpers --> Assertions
        TestHelpers --> DataGen
        
        subgraph "Key Testing Components"
            ArrayEq["assertArrayEq()"]
            ArrayNear["assertArrayNear()"]
            PrintContext["printContext()"]
            ReadTests["readTests()"]
        end
        
        Assertions --> ArrayEq
        Assertions --> ArrayNear
        Assertions --> PrintContext
        DataGen --> ReadTests
    end
```

### Writing Tests

When writing tests for ArrayFire, you can use the following pattern:

1. Create a test fixture for your data type
2. Use the TYPED_TEST_SUITE macro to register your types
3. Write tests using the TYPED_TEST macro
4. Use assertion macros like ASSERT_ARRAYS_EQ or ASSERT_ARRAYS_NEAR

Example test structure:
```cpp
// 1. Create test fixture
template<typename T>
class MyTest : public ::testing::Test {};

// 2. Register types
typedef ::testing::Types<float, double, int> TestTypes;
TYPED_TEST_SUITE(MyTest, TestTypes);

// 3. Write test
TYPED_TEST(MyTest, MyFunctionTest) {
    // Create test arrays
    array a = randu(5, 5, (af::dtype)dtype_traits<TypeParam>::af_type);
    array b = myFunction(a);
    
    // 4. Use assertion
    ASSERT_ARRAYS_EQ(expected, b);
}
```

Sources: [test/testHelpers.hpp:25-100](), [test/testHelpers.hpp:282-399](), [test/reduce.cpp:35-46](), [test/reduce.cpp:179-188]()

## Adding New Functions to ArrayFire

Adding a new function to ArrayFire involves implementing it at multiple layers:

1. **C++ API**: Create user-facing function in src/api/cpp/
2. **C API**: Implement C interface in src/api/c/
3. **Backend Implementation**: Implement for each backend (CPU, CUDA, OpenCL, OneAPI)
4. **Testing**: Write tests to verify functionality
5. **Documentation**: Document the function in headers and examples

### Example: Implementing a Reduction Function

To implement a new reduction function like `sumByKey`, you would need to:

1. Define the C++ API in src/api/cpp/reduce.cpp:
   ```cpp
   void sumByKey(array &keys_out, array &vals_out, const array &keys,
                const array &vals, const int dim) {
       af_array okeys, ovals;
       AF_THROW(af_sum_by_key(&okeys, &ovals, keys.get(), vals.get(),
                             getFNSD(dim, vals.dims())));
       keys_out = array(okeys);
       vals_out = array(ovals);
   }
   ```

2. Implement the C API in src/api/c/reduce.cpp with type dispatching:
   ```cpp
   template<af_op_t op, typename Ti, typename Tk, typename To>
   static inline void reduce_by_key(af_array *keys_out, af_array *vals_out,
                                   const af_array keys, const af_array vals,
                                   const int dim, bool change_nan,
                                   double nanval) {
       Array<Tk> oKeyArray = createEmptyArray<Tk>(dim4());
       Array<To> oValArray = createEmptyArray<To>(dim4());
       reduce_by_key<op, Ti, Tk, To>(oKeyArray, oValArray, getArray<Tk>(keys),
                                    getArray<Ti>(vals), dim, change_nan, nanval);
       *keys_out = getHandle(oKeyArray);
       *vals_out = getHandle(oValArray);
   }
   ```

3. Implement backend-specific versions in respective directories

4. Write tests in test/reduce.cpp

Sources: [src/api/cpp/reduce.cpp:29-45](), [src/api/c/reduce.cpp:45-59](), [test/reduce.cpp:356-392]()

## Debugging ArrayFire Code

ArrayFire provides several environment variables to aid in debugging:

| Environment Variable | Purpose |
|---------------------|---------|
| AF_PRINT_ERRORS=1 | Makes exceptions more verbose and detailed |
| AF_TRACE=all | Logs detailed information about operations |
| AF_JIT_KERNEL_TRACE=stdout | Prints generated JIT kernels to stdout |
| AF_OPENCL_SHOW_BUILD_INFO=1 | Shows OpenCL kernel compilation details |
| AF_MEM_DEBUG=1 | Disables memory caching for easier debugging |
| AF_MAX_BUFFERS | Controls memory buffer threshold for garbage collection |

### Using Tracing for Debugging

When debugging ArrayFire code, enabling tracing can provide valuable information:

```bash
AF_TRACE=mem,jit ./myprogram
```

This will show memory allocations/deallocations and JIT kernel compilation information.

Sources: [docs/pages/configuring_arrayfire_environment.md:9-267](), [docs/pages/debugging.md:1-26]()

## Testing System Details

The ArrayFire testing system uses Google Test and provides custom assertions and utilities specifically for testing array operations.

### Key Testing Utilities

- `ASSERT_ARRAYS_EQ`: Compare arrays for exact equality
- `ASSERT_ARRAYS_NEAR`: Compare arrays with tolerance
- `ASSERT_VEC_ARRAY_EQ`: Compare vectors with arrays
- `ASSERT_SUCCESS`: Check if an ArrayFire function succeeded

### Customizing Tests for Different Backends

Tests can be skipped for specific backends or when certain features are not available:

```cpp
UNSUPPORTED_BACKEND(AF_BACKEND_CUDA)  // Skip test on CUDA backend
LAPACK_ENABLED_CHECK()  // Skip if LAPACK is not available
IMAGEIO_ENABLED_CHECK()  // Skip if Image I/O is not available
```

Sources: [test/testHelpers.hpp:401-537](), [test/testHelpers.hpp:241-264]()

## Configuration for Development

ArrayFire can be configured through environment variables for a better development experience:

### Environment Variables for Backend Selection

```bash
# Select the default backend
AF_CUDA_DEFAULT_DEVICE=0  # Use first CUDA device
AF_OPENCL_DEFAULT_DEVICE=1  # Use second OpenCL device
AF_ONEAPI_DEFAULT_DEVICE=0  # Use first oneAPI device

# Restrict OpenCL device types
AF_OPENCL_DEVICE_TYPE=CPU  # Use only CPU OpenCL devices
```

### JIT Configuration for Development

```bash
# Control JIT tree height
AF_CUDA_MAX_JIT_LEN=50  # Force evaluation after 50 operations
AF_OPENCL_MAX_JIT_LEN=50  # Force evaluation after 50 operations
AF_CPU_MAX_JIT_LEN=50  # Force evaluation after 50 operations

# Trace JIT kernels
AF_JIT_KERNEL_TRACE=/tmp/kernels  # Save kernels to directory
```

Sources: [docs/pages/configuring_arrayfire_environment.md:31-99](), [docs/pages/configuring_arrayfire_environment.md:207-229](), [docs/pages/configuring_arrayfire_environment.md:243-266]()

## Using Multiple Backends in Development

When developing with multiple backends, the Unified backend allows runtime switching between backends:

```cpp
// Example of using multiple backends in development/testing code
try {
    af::setBackend(AF_BACKEND_CPU);
    // Test with CPU backend
} catch (af::exception& e) {
    fprintf(stderr, "CPU backend test failed: %s\n", e.what());
}

try {
    af::setBackend(AF_BACKEND_CUDA);
    // Test with CUDA backend
} catch (af::exception& e) {
    fprintf(stderr, "CUDA backend test failed: %s\n", e.what());
}
```

When using the Unified backend during development, it's important not to mix arrays created with different backends:

```cpp
// This will throw an exception
af::setBackend(AF_BACKEND_CUDA);
af::array A = af::randu(5, 5);

af::setBackend(AF_BACKEND_OPENCL);
af::array B = af::constant(10, 5, 5);
af::array C = af::matmul(A, B);  // Error: Backend mismatch
```

Sources: [examples/unified/basic.cpp:35-65](), [docs/pages/unified_backend.md:168-193]()

---

# Page: Testing System

# Testing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CMakeModules/AFInstallDirs.cmake](CMakeModules/AFInstallDirs.cmake)
- [CMakeModules/ArrayFireConfig.cmake.in](CMakeModules/ArrayFireConfig.cmake.in)
- [CMakeModules/CPackConfig.cmake](CMakeModules/CPackConfig.cmake)
- [CMakeModules/platform.cmake](CMakeModules/platform.cmake)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [include/af/compatible.h](include/af/compatible.h)
- [src/api/c/CMakeLists.txt](src/api/c/CMakeLists.txt)
- [src/api/c/gaussian_kernel.cpp](src/api/c/gaussian_kernel.cpp)
- [src/api/c/reduce.cpp](src/api/c/reduce.cpp)
- [src/api/cpp/CMakeLists.txt](src/api/cpp/CMakeLists.txt)
- [src/api/cpp/gaussian_kernel.cpp](src/api/cpp/gaussian_kernel.cpp)
- [src/api/cpp/meanvar.cpp](src/api/cpp/meanvar.cpp)
- [src/api/cpp/reduce.cpp](src/api/cpp/reduce.cpp)
- [src/api/unified/CMakeLists.txt](src/api/unified/CMakeLists.txt)
- [src/backend/common/CMakeLists.txt](src/backend/common/CMakeLists.txt)
- [src/backend/cpu/CMakeLists.txt](src/backend/cpu/CMakeLists.txt)
- [src/backend/cpu/ireduce.cpp](src/backend/cpu/ireduce.cpp)
- [src/backend/cpu/ireduce.hpp](src/backend/cpu/ireduce.hpp)
- [src/backend/cpu/kernel/sort_by_key/CMakeLists.txt](src/backend/cpu/kernel/sort_by_key/CMakeLists.txt)
- [src/backend/cuda/CMakeLists.txt](src/backend/cuda/CMakeLists.txt)
- [src/backend/cuda/ireduce.cpp](src/backend/cuda/ireduce.cpp)
- [src/backend/cuda/ireduce.hpp](src/backend/cuda/ireduce.hpp)
- [src/backend/cuda/kernel/ireduce.cuh](src/backend/cuda/kernel/ireduce.cuh)
- [src/backend/opencl/CMakeLists.txt](src/backend/opencl/CMakeLists.txt)
- [src/backend/opencl/ireduce.cpp](src/backend/opencl/ireduce.cpp)
- [src/backend/opencl/ireduce.hpp](src/backend/opencl/ireduce.hpp)
- [src/backend/opencl/kernel/iops.cl](src/backend/opencl/kernel/iops.cl)
- [src/backend/opencl/kernel/ireduce_dim.cl](src/backend/opencl/kernel/ireduce_dim.cl)
- [src/backend/opencl/kernel/ireduce_first.cl](src/backend/opencl/kernel/ireduce_first.cl)
- [src/backend/opencl/kernel/scan_by_key/CMakeLists.txt](src/backend/opencl/kernel/scan_by_key/CMakeLists.txt)
- [src/backend/opencl/kernel/sort_by_key/CMakeLists.txt](src/backend/opencl/kernel/sort_by_key/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/imageio.cpp](test/imageio.cpp)
- [test/reduce.cpp](test/reduce.cpp)
- [test/testHelpers.hpp](test/testHelpers.hpp)

</details>



This document describes the testing system used in ArrayFire, outlining how tests are organized, configured, and executed to verify the correctness of the library across different backends (CPU, CUDA, OpenCL, and oneAPI) and data types.

## Overview

ArrayFire uses Google Test (GTest) as its testing framework, with custom extensions to handle testing across multiple backends and specific ArrayFire functionality. The testing system is designed to ensure that all ArrayFire functions work correctly across different backends, data types, and dimensions.

```mermaid
flowchart TD
    subgraph "ArrayFire Testing System"
        TestFramework["Google Test Framework"] --> TestHelpers["ArrayFire Test Helpers"]
        TestHelpers --> TestMacros["Custom Test Macros"]
        TestHelpers --> ComparisonUtils["Array Comparison Utilities"]
        
        TestFramework --> TestTypes["Typed/Parameterized Tests"]
        TestFramework --> TestRegistration["Test Registration"]
        
        TestRegistration --> |"For Each Backend"| BackendTests["Backend-Specific Tests"]
        BackendTests --> CPUTests["CPU Tests"]
        BackendTests --> CUDATests["CUDA Tests"]
        BackendTests --> OpenCLTests["OpenCL Tests"]
        BackendTests --> OneAPITests["OneAPI Tests"]
        BackendTests --> UnifiedTests["Unified Tests"]
    end
```

Sources: [test/CMakeLists.txt:1-145](), [test/testHelpers.hpp:1-80]()

## Test Configuration

The testing system is configured through CMake, primarily in the `test/CMakeLists.txt` file. Several options control test behavior:

| Option | Description |
|--------|-------------|
| `AF_CTEST_SEPARATED` | When enabled, each test case runs as a separate CTest |
| `AF_WITH_RELATIVE_TEST_DIR` | Use relative paths for test data (used for CI) |
| `AF_TEST_WITH_MTX_FILES` | Download and run tests on large matrices from sparse.tamu.edu |
| `AF_SKIP_UNSUPPORTED_TESTS` | Skip tests for unsupported functions instead of failing them |

Source: [test/CMakeLists.txt:8-21]()

## Test Data Management

Test data comes from several sources:

1. **Local test data directory** (`TEST_DIR`) - Contains small test cases
2. **Downloaded matrix market files** - For sparse matrix tests (when enabled)
3. **Generated data** - Created during test execution

When `AF_WITH_RELATIVE_TEST_DIR` is enabled, the system uses a relative path for test data. Otherwise, it downloads test data from the ArrayFire repository.

Source: [test/CMakeLists.txt:91-106]()

## Test Creation

The `make_test` function in `CMakeLists.txt` is responsible for creating tests for each enabled backend. This function:

1. Creates a test executable for each backend
2. Sets up include directories and library dependencies
3. Configures compile definitions
4. Registers the test with CTest

```mermaid
flowchart TD
    subgraph "Test Creation Process"
        direction LR
        makeTest["make_test() Function"] --> |"For each enabled backend"| createExe["Create Test Executable"]
        createExe --> setupIncludes["Setup Include Directories"]
        setupIncludes --> linkLibs["Link Backend Library"]
        linkLibs --> defineSymbols["Define Backend Symbol"]
        defineSymbols --> registerTest["Register with af_add_test()"] 
    end
```

Source: [test/CMakeLists.txt:192-280]()

### Options for `make_test`

The `make_test` function accepts several options:

| Option | Description |
|--------|-------------|
| `CXX11` | Compile with C++11 support (tests strive to be C++98 compliant by default) |
| `SERIAL` | Tests will be run serially (important for tests that modify global state) |
| `USE_MMIO` | Tests that use Matrix Market IO functionality |
| `BACKENDS` | Specify which backends to target (by default, all enabled backends) |

Source: [test/CMakeLists.txt:192-194]()

## Test Helpers

The `testHelpers.hpp` file provides utilities for writing tests, including:

1. **Array comparison functions** - Check if ArrayFire arrays are equal or nearly equal
2. **Custom assertion macros** - Simplify common testing patterns
3. **Type checking utilities** - Skip tests for unsupported types
4. **Data loading utilities** - Load test data from files

Source: [test/testHelpers.hpp:145-165](), [test/testHelpers.hpp:236-266]()

### Custom Assertion Macros

ArrayFire provides custom assertion macros that simplify testing array operations:

| Macro | Description |
|-------|-------------|
| `ASSERT_ARRAYS_EQ` | Assert that two arrays are exactly equal |
| `ASSERT_ARRAYS_NEAR` | Assert that two arrays are approximately equal within a tolerance |
| `ASSERT_IMAGES_NEAR` | Assert that two images are approximately equal (specialized for image data) |
| `ASSERT_VEC_ARRAY_EQ` | Assert that a vector and an array are equal |
| `ASSERT_VEC_ARRAY_NEAR` | Assert that a vector and an array are approximately equal |
| `ASSERT_SUCCESS` | Assert that an ArrayFire function returns `AF_SUCCESS` |

Source: [test/testHelpers.hpp:402-456]()

### Example: Array Comparison

Below is an example of the array comparison logic used in the testing system:

```mermaid
flowchart TD
    subgraph "Array Comparison Process"
        compareArrays["compareArraysRMSD()"] --> checkTypes["Check Data Types"]
        checkTypes --> extractData["Extract Array Data"]
        extractData --> computeRMSD["Compute Root Mean Square Deviation"]
        computeRMSD --> compareTolerance["Compare Against Tolerance"]
        compareTolerance --> |"Pass/Fail"| result["Test Result"]
    end
```

Source: [test/testHelpers.hpp:159-163]()

## Test Types

ArrayFire uses several patterns for testing different aspects of the library:

### Basic Tests

Simple test cases that verify basic functionality:

```cpp
TEST(Category, TestName) {
    // Test code
    ASSERT_SUCCESS(af_function_call());
}
```

### Typed Tests

Tests that run with multiple data types:

```cpp
template<typename T>
class TestClass : public ::testing::Test {};

typedef ::testing::Types<float, double, int> TestTypes;
TYPED_TEST_SUITE(TestClass, TestTypes);

TYPED_TEST(TestClass, TestName) {
    // Test code using TypeParam
}
```

Source: [test/reduce.cpp:36-46]()

### Reduction Tests

Tests for operations that reduce array dimensions (sum, min, max, etc.):

```cpp
TYPED_TEST(Reduce, Test_sum) {
    reduceTest<TypeParam, typename promote_type<TypeParam, af_sum>::type, af_sum>(
        string(TEST_DIR "/reduce/sum.test"));
}
```

The reduction tests verify that operations correctly handle:
- Different input data types
- Different output data types (including type promotion)
- Different dimensions to reduce along
- NaN handling
- Special cases like reduction by key

Source: [test/reduce.cpp:179-199]()

### Backend-Specific Tests

Some tests are specific to a particular backend:

```cpp
if(OpenCL_FOUND) {
  make_test(SRC ocl_ext_context.cpp
            LIBRARIES OpenCL::OpenCL OpenCL::cl2hpp
            BACKENDS "opencl"
            CXX11)
}
```

Source: [test/CMakeLists.txt:365-368]()

## Testing Multiple Backends

Tests are automatically created for all enabled backends (CPU, CUDA, OpenCL, OneAPI, Unified). The system handles backend-specific features:

1. **Type Support** - Some backends may not support certain types (e.g., double precision)
2. **Feature Support** - Some features might not be available on all backends
3. **Performance Characteristics** - Tests can account for backend-specific performance

```mermaid
flowchart TD
    subgraph "Backend Test Distribution"
        testFile["Test File"] --> |"make_test()"| backends["Generate for Each Backend"]
        backends --> cpuBackend["CPU Backend Test"]
        backends --> cudaBackend["CUDA Backend Test"]
        backends --> openclBackend["OpenCL Backend Test"]
        backends --> oneapiBackend["OneAPI Backend Test"]
        backends --> unifiedBackend["Unified Backend Test"]
        
        cpuBackend --> |"af_add_test()"| ctest["Register with CTest"]
        cudaBackend --> |"af_add_test()"| ctest
        openclBackend --> |"af_add_test()"| ctest
        oneapiBackend --> |"af_add_test()"| ctest
        unifiedBackend --> |"af_add_test()"| ctest
    end
```

Source: [test/CMakeLists.txt:108-126](), [test/CMakeLists.txt:192-280]()

### Handling Unsupported Features

The testing system provides macros to handle cases where certain features or types aren't supported on specific backends:

```cpp
// Skip test if current backend doesn't support double precision
SUPPORTED_TYPE_CHECK(double);

// Skip if function is unsupported on current backend
UNSUPPORTED_BACKEND(af::getBackendType());

// Skip test if LAPACK isn't available
LAPACK_ENABLED_CHECK();
```

Source: [test/testHelpers.hpp:243-259]()

## Testing Workflow

The typical workflow for running tests is:

1. Configure with CMake
2. Build the test targets
3. Run the tests using CTest

```bash
mkdir build && cd build
cmake ..
make
ctest
```

For more granular testing, you can run specific test executables directly:

```bash
./test_reduce_cuda    # Run reduction tests on CUDA backend
./test_blas_opencl    # Run BLAS tests on OpenCL backend
```

## Example: Reduction Test

Let's examine how a reduction test works in practice:

1. The `reduce.cpp` file defines tests for reduction operations like `sum`, `min`, `max`
2. It uses template parameters to test different input and output types
3. It tests reduction along different dimensions
4. It tests both C API and C++ API

The test verifies:
- Correct numerical results
- Proper type promotion (e.g., char→int for sum operation)
- Handling of edge cases (like single-element arrays)
- NaN handling through optional replacement value

Source: [test/reduce.cpp:50-120](), [test/reduce.cpp:235-269]()

## CUDA-Specific Testing

For CUDA backend tests, the system uses a special mechanism to compile CUDA code and link it with the test:

```cpp
if(AF_BUILD_CUDA) {
  if(CUDA_FOUND) {
    include(AFcuda_helpers)
    foreach(backend ${enabled_backends})
      set(cuda_test_backends "cuda" "unified")
      if(${backend} IN_LIST cuda_test_backends)
        # CUDA-specific test setup
        set(target test_cuda_${backend})
        add_executable(${target} cuda.cu)
        # ... additional configuration ...
      endif()
    endforeach()
  endif()
endif()
```

This allows testing CUDA-specific functionality and interactions between the CUDA backend and other ArrayFire components.

Source: [test/CMakeLists.txt:381-425]()

## Summary

The ArrayFire testing system provides:

1. A consistent way to test functionality across multiple backends
2. Type-parameterized tests to ensure operations work with all supported data types
3. Custom assertion macros for comparing array results
4. Backend-specific testing capabilities
5. Support for both simple unit tests and more complex integration tests

By using this testing system, ArrayFire ensures consistent behavior across different platforms, backends, and data types.

Sources: [test/CMakeLists.txt](), [test/testHelpers.hpp](), [test/reduce.cpp](), [test/imageio.cpp]()

---

# Page: Adding New Functions

# Adding New Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md)
- [README.md](README.md)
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
- [examples/unified/basic.cpp](examples/unified/basic.cpp)
- [src/api/c/binary.cpp](src/api/c/binary.cpp)
- [src/api/c/complex.cpp](src/api/c/complex.cpp)
- [src/api/c/implicit.cpp](src/api/c/implicit.cpp)
- [src/api/c/implicit.hpp](src/api/c/implicit.hpp)
- [src/api/c/norm.cpp](src/api/c/norm.cpp)
- [src/api/c/optypes.hpp](src/api/c/optypes.hpp)
- [src/api/c/unary.cpp](src/api/c/unary.cpp)
- [src/api/cpp/unary.cpp](src/api/cpp/unary.cpp)
- [src/backend/common/jit/BufferNodeBase.hpp](src/backend/common/jit/BufferNodeBase.hpp)
- [src/backend/common/jit/NaryNode.hpp](src/backend/common/jit/NaryNode.hpp)
- [src/backend/common/jit/Node.cpp](src/backend/common/jit/Node.cpp)
- [src/backend/common/jit/Node.hpp](src/backend/common/jit/Node.hpp)
- [src/backend/common/jit/ScalarNode.hpp](src/backend/common/jit/ScalarNode.hpp)
- [src/backend/common/jit/ShiftNodeBase.hpp](src/backend/common/jit/ShiftNodeBase.hpp)
- [src/backend/cpu/binary.hpp](src/backend/cpu/binary.hpp)
- [src/backend/cpu/jit/BinaryNode.hpp](src/backend/cpu/jit/BinaryNode.hpp)
- [src/backend/cpu/jit/BufferNode.hpp](src/backend/cpu/jit/BufferNode.hpp)
- [src/backend/cpu/jit/Node.hpp](src/backend/cpu/jit/Node.hpp)
- [src/backend/cpu/jit/ScalarNode.hpp](src/backend/cpu/jit/ScalarNode.hpp)
- [src/backend/cpu/jit/UnaryNode.hpp](src/backend/cpu/jit/UnaryNode.hpp)
- [src/backend/cpu/unary.hpp](src/backend/cpu/unary.hpp)
- [src/backend/cuda/binary.hpp](src/backend/cuda/binary.hpp)
- [src/backend/cuda/jit.cpp](src/backend/cuda/jit.cpp)
- [src/backend/cuda/kernel/jit.cuh](src/backend/cuda/kernel/jit.cuh)
- [src/backend/cuda/unary.hpp](src/backend/cuda/unary.hpp)
- [src/backend/opencl/binary.hpp](src/backend/opencl/binary.hpp)
- [src/backend/opencl/cast.hpp](src/backend/opencl/cast.hpp)
- [src/backend/opencl/jit.cpp](src/backend/opencl/jit.cpp)
- [src/backend/opencl/kernel/jit.cl](src/backend/opencl/kernel/jit.cl)
- [src/backend/opencl/unary.hpp](src/backend/opencl/unary.hpp)
- [test/binary.cpp](test/binary.cpp)
- [test/math.cpp](test/math.cpp)
- [test/norm.cpp](test/norm.cpp)

</details>



This guide explains the process of extending ArrayFire by adding new functionality. It covers the steps needed to implement new mathematical operations, array manipulations, and other functions across ArrayFire's multiple backends (CPU, CUDA, OpenCL, and oneAPI). For information about the overall architecture of ArrayFire, see [Architecture](#2).

## Function Architecture in ArrayFire

ArrayFire follows a layered architecture where functions are implemented across different backends but exposed through a unified API. When adding a new function, you'll need to implement it for each backend and create appropriate API bindings.

```mermaid
graph TD
    subgraph "Function Implementation Flow"
        API["API Layer (C/C++)"] --> |"Dispatch"| Backend["Backend Selection"]
        Backend --> |"Function Call"| Impl["Backend-specific Implementation"]
        Impl --> |"Optional JIT"| JIT["JIT Compilation"]
        JIT --> |"Execution"| Device["Device Execution"]
    end
```

Sources: [src/api/c/unary.cpp](2-145), [src/api/c/binary.cpp](2-184)

## Types of Functions in ArrayFire

ArrayFire supports several categories of functions, each with its own implementation pattern:

| Function Type | Description | Common Pattern | Example |
|---------------|-------------|----------------|---------|
| Unary | Operations with one input array | Implemented across backends via macros | `sin`, `exp`, `abs` |
| Binary | Operations with two input arrays | Implemented with element-wise operations | `add`, `mul`, `div` |
| Reduction | Reduces an array along dimensions | Specialized kernels across backends | `sum`, `mean`, `max` |
| Linear Algebra | Matrix operations | Often uses external libraries (MKL, cuBLAS) | `matmul`, `solve` |
| Image Processing | Image manipulation | Specialized implementations | `resize`, `rotate` |

Sources: [src/backend/cuda/unary.hpp](1-78), [src/backend/opencl/unary.hpp](1-29), [src/backend/cpu/unary.hpp](1-40), [src/api/c/binary.cpp](1-184)

## Step-by-Step Guide to Adding a New Function

### 1. Define the Operation Type

First, add your operation to the operation types in `src/api/c/optypes.hpp`:

```mermaid
graph LR
    AddOP["1. Add operation to optypes.hpp"] --> DefineOp["2. Define af_XXX_t enum value"]
    DefineOp --> ForwardDecl["3. Add forward declarations"]
```

Sources: [src/api/c/optypes.hpp](1-6)

### 2. Implement Backend-Specific Versions

Implement the function for each backend (CPU, CUDA, OpenCL, and if applicable, oneAPI).

#### 2.1 Unary Function Implementation

For a unary function (one input), you'll typically need to:

```mermaid
flowchart TD
    subgraph "Unary Function Implementation"
        direction TB
        A["Add function declaration/definition to backend header"] --> B["Implement function evaluation logic"]
        B --> C["Register function with JIT system"]
        C --> D["Add necessary macros/helpers"]
    end

    subgraph "Backend Implementation Files"
        CPU["CPU: src/backend/cpu/unary.hpp"]
        CUDA["CUDA: src/backend/cuda/unary.hpp"]
        OpenCL["OpenCL: src/backend/opencl/unary.hpp"]
    end

    A --> CPU
    A --> CUDA
    A --> OpenCL
```

For the CPU backend, implement in `src/backend/cpu/unary.hpp`:

Sources: [src/backend/cpu/unary.hpp](30-86)

For the CUDA backend, implement in `src/backend/cuda/unary.hpp`:

Sources: [src/backend/cuda/unary.hpp](20-78)

For the OpenCL backend, implement in `src/backend/opencl/unary.hpp`:

Sources: [src/backend/opencl/unary.hpp](19-29)

#### 2.2 Binary Function Implementation

For binary functions (two inputs), the pattern is similar:

Sources: [src/backend/opencl/binary.hpp](20-116), [src/backend/cuda/binary.hpp](20-34)

### 3. Implement the API Functions

Next, create C and C++ API functions in the appropriate files:

```mermaid
flowchart TD
    subgraph "API Implementation"
        direction TB
        A["Define C API function in appropriate file"] --> B["Handle input validation"]
        B --> C["Select appropriate backend implementation"]
        C --> D["Call backend-specific function"]
        D --> E["Return result"]
    end
```

#### 3.1 For a Unary Function:

In `src/api/c/unary.cpp`:

Sources: [src/api/c/unary.cpp](71-96), [src/api/c/unary.cpp](125-174)

For complex-valued functions:

Sources: [src/api/c/unary.cpp](98-124), [src/api/c/complex.cpp](1-6)

#### 3.2 For a Binary Function:

In `src/api/c/binary.cpp`:

Sources: [src/api/c/binary.cpp](120-180)

### 4. Register with the JIT System

If your function can benefit from JIT optimization, you'll need to integrate it with the JIT system:

```mermaid
flowchart TD
    subgraph "JIT Integration"
        direction TB
        A["Create appropriate Node class"] --> B["Implement genKerName"]
        B --> C["Implement genFuncs"]
        C --> D["Implement other Node methods"]
    end

    subgraph "JIT Node Types"
        UN["UnaryNode"]
        BN["BinaryNode"]
        NN["NaryNode"]
    end

    A --> UN
    A --> BN
    A --> NN
```

Sources: [src/backend/common/jit/Node.hpp](127-190), [src/backend/common/jit/NaryNode.hpp](1-5)

For CUDA JIT:

Sources: [src/backend/cuda/jit.cpp](67-318)

For OpenCL JIT:

Sources: [src/backend/opencl/jit.cpp](65-270)

### 5. Update Kernel Strings

For CUDA and OpenCL backends, you'll need to update the kernel string files:

CUDA:
Sources: [src/backend/cuda/kernel/jit.cuh](10-21)

OpenCL:
Sources: [src/backend/opencl/kernel/jit.cl](10-42)

### 6. Register in the API

Add the appropriate macro to register your function in the API:

For unary functions:
Sources: [src/api/c/unary.cpp](126-143)

For binary functions:
Sources: [src/api/c/binary.cpp](120-180)

### 7. Write Tests

Create tests to verify your function works correctly:

Sources: [test/binary.cpp](56-104), [test/math.cpp](30-41)

## Examples

### Adding a New Unary Function

Let's look at how a typical unary function (like `sigmoid`) is implemented:

```mermaid
graph TD
    subgraph "Sigmoid Function Implementation"
        CPUImpl["CPU: sigmoid(T in) returns 1.0/(1+exp(-in))"]
        CUDAImpl["CUDA: UNARY_DECL(sigmoid, &quot;__sigmoid&quot;)"]
        OCLImpl["OpenCL: UNARY_DECL(sigmoid, &quot;__sigmoid&quot;)"]
        APIImpl["C API: UNARY(sigmoid)"]
        
        CPUImpl --> APIImpl
        CUDAImpl --> APIImpl
        OCLImpl --> APIImpl
    end
```

CPU Implementation:
Sources: [src/backend/cpu/unary.hpp](20-23), [src/backend/cpu/unary.hpp](64)

CUDA Implementation:
Sources: [src/backend/cuda/unary.hpp](47-48)

OpenCL Implementation:
Sources: [src/backend/opencl/unary.hpp](47-48)

API Registration:
Sources: [src/api/c/unary.cpp](144)

### Adding a New Binary Function

Binary functions like `add` follow a similar pattern:

```mermaid
graph TD
    subgraph "Binary Function Implementation"
        CPUImpl["CPU: Implement operation in BinOp struct"]
        CUDAImpl["CUDA: BINARY_TYPE_1(add)"]
        OCLImpl["OpenCL: BINARY_TYPE_1(add)"]
        APIImpl["C API: af_add function"]
        
        CPUImpl --> APIImpl
        CUDAImpl --> APIImpl
        OCLImpl --> APIImpl
    end
```

CUDA Implementation:
Sources: [src/backend/cuda/binary.hpp](36)

OpenCL Implementation:
Sources: [src/backend/opencl/binary.hpp](41)

API Implementation:
Sources: [src/api/c/binary.cpp](282-302)

## Best Practices

### Performance Considerations

1. **Minimize Memory Transfers**: Avoid unnecessary memory transfers between host and device.
2. **Leverage JIT**: Utilize the JIT system for kernel fusion and optimization.
3. **Backend-Specific Optimizations**: Consider specific optimizations for each backend.

### Code Structure and Consistency

1. **Follow Existing Patterns**: Maintain consistency with existing function implementations.
2. **Documentation**: Add appropriate documentation comments.
3. **Error Handling**: Include proper error checking and validation.
4. **Testing**: Thoroughly test across all supported backends and data types.

### Numerical Precision

1. **Handling Different Data Types**: Ensure your function works correctly with all relevant data types.
2. **Special Cases**: Handle edge cases (NaN, Inf, etc.) appropriately.
3. **Complex Numbers**: If applicable, implement special handling for complex values.

Sources: [src/api/c/unary.cpp](175-562), [test/binary.cpp](356-380)

## Testing Your New Function

Create comprehensive tests that verify:

1. Correctness across different data types
2. Performance characteristics
3. Behavior with edge cases
4. Consistency across backends

Sources: [test/binary.cpp](56-104), [test/math.cpp](30-41)