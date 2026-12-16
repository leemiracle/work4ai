<!-- source: DeepWiki mcp.deepwiki.com · repo arrayfire/arrayfire · page 2 Architecture · fetched 2026-11-17 -->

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

