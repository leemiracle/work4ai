<!-- source: DeepWiki mcp.deepwiki.com · repo parallel101/course · page 5 CUDA Programming · fetched 2026-11-17 -->

# CUDA Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09/01_texture/08/CMakeLists.txt](09/01_texture/08/CMakeLists.txt)
- [09/01_texture/08/CudaArray.cuh](09/01_texture/08/CudaArray.cuh)
- [09/01_texture/08/CudaStream.cuh](09/01_texture/08/CudaStream.cuh)
- [09/01_texture/08/main.cu](09/01_texture/08/main.cu)
- [09/01_texture/08/writevdb.cpp](09/01_texture/08/writevdb.cpp)
- [09/01_texture/08/writevdb.h](09/01_texture/08/writevdb.h)
- [09/slides.pptx](09/slides.pptx)
- [slides/cudagemm/CMakeLists.txt](slides/cudagemm/CMakeLists.txt)
- [slides/cudagemm/cloth.cu](slides/cudagemm/cloth.cu)
- [slides/moderncuda/CMakeLists.txt](slides/moderncuda/CMakeLists.txt)
- [slides/moderncuda/README.md](slides/moderncuda/README.md)
- [slides/moderncuda/cudapp.cuh](slides/moderncuda/cudapp.cuh)
- [slides/moderncuda/debug.hpp](slides/moderncuda/debug.hpp)
- [slides/moderncuda/example/example.cu](slides/moderncuda/example/example.cu)
- [slides/moderncuda/example/kernel.cu](slides/moderncuda/example/kernel.cu)
- [slides/moderncuda/example/kernel.ptx](slides/moderncuda/example/kernel.ptx)
- [slides/moderncuda/main.cu](slides/moderncuda/main.cu)
- [slides/moderncuda/tinybench.cpp](slides/moderncuda/tinybench.cpp)
- [slides/moderncuda/tinybench.hpp](slides/moderncuda/tinybench.hpp)
- [slides/moderncuda/try_fix_amx.hpp](slides/moderncuda/try_fix_amx.hpp)
- [slides/uncommon/README.md](slides/uncommon/README.md)
- [tools/concat.sh](tools/concat.sh)

</details>



This document provides an overview of CUDA programming concepts and usage within the parallel computing course. CUDA (Compute Unified Device Architecture) is NVIDIA's parallel computing platform and API model that enables developers to use NVIDIA GPUs for general-purpose computing. The page covers CUDA fundamentals, setup procedures, memory management, kernel programming, and practical examples from the course codebase.

## Introduction to CUDA

CUDA enables developers to leverage GPUs for general-purpose parallel computing. In this course, CUDA is used to implement parallel algorithms with focus on modern C++ integration.

Key features of CUDA programming:
- Use of specialized hardware (GPUs) for data-parallel computation
- Programming model specifically designed for parallel processing
- Ability to achieve significant performance gains for suitable workloads

Sources: [slides/moderncuda/README.md:1-10]()

## CUDA Execution Model

CUDA code is organized into functions that execute either on the CPU (host) or GPU (device). Understanding the execution model is essential for effective CUDA programming.

### CUDA Function Types

CUDA defines three function type qualifiers that determine where the function executes:

| Function Type | Executed On | Called From | Qualifier |
|---------------|-------------|-------------|-----------|
| Host | CPU | CPU only | `__host__` |
| Device | GPU | GPU only | `__device__` |
| Global | GPU | CPU or GPU | `__global__` |

- `__host__` functions: Standard C++ functions executed on the CPU
- `__device__` functions: Execute on the GPU, callable only from GPU code
- `__global__` functions: Special functions (kernels) that execute on the GPU but are called from CPU code

Functions without qualifiers default to `__host__` only. Functions can also be declared with both `__host__ __device__` to generate code for both environments.

Sources: [slides/moderncuda/README.md:290-307](), [slides/moderncuda/example/example.cu:4-16]()

### GPU Thread Organization

```mermaid
flowchart TD
    subgraph "CUDA Program Execution Hierarchy"
        Grid["Grid"] --> B1["Block (0,0)"]
        Grid --> B2["Block (1,0)"]
        Grid --> B3["Block (0,1)"]
        Grid --> B4["Block (1,1)"]
        
        B1 --> T1["Thread (0,0)"]
        B1 --> T2["Thread (1,0)"]
        B1 --> T3["Thread (0,1)"]
        B1 --> T4["Thread (1,1)"]
        
        T1 --> K["Kernel Code Execution"]
    end
```

CUDA organizes parallel execution into a hierarchy:

1. **Grid**: The entire workload, consisting of multiple blocks
2. **Block**: A group of threads that can synchronize and share memory
3. **Thread**: The basic unit of execution

CUDA provides built-in variables to identify threads:
- `threadIdx.x`, `threadIdx.y`, `threadIdx.z`: Thread index within a block
- `blockIdx.x`, `blockIdx.y`, `blockIdx.z`: Block index within the grid
- `blockDim.x`, `blockDim.y`, `blockDim.z`: Block dimensions (number of threads)
- `gridDim.x`, `gridDim.y`, `gridDim.z`: Grid dimensions (number of blocks)

These variables are used to distribute work among threads, as seen in kernel functions throughout the codebase.

Sources: [slides/moderncuda/README.md:306-316](), [09/01_texture/08/main.cu:11-15]()

## CUDA Development Environment

### Hardware Requirements

CUDA requires NVIDIA GPU hardware for execution:
- Minimum: GTX 1060 or equivalent (older cards can work but with limited feature support)
- Recommended: Modern NVIDIA GPUs for better performance and feature support

### Software Setup

CUDA development requires:
1. NVIDIA GPU drivers
2. CUDA Toolkit (includes NVCC compiler)

The specific installation steps depend on your operating system, with examples provided in the course materials for Linux.

Sources: [slides/moderncuda/README.md:8-21]()

### CMake Configuration

The codebase uses CMake to configure CUDA projects. Key CMake settings include:

```cmake
# Set C++ and CUDA standard versions
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CUDA_STANDARD 20)

# Enable modern C++ features in CUDA
set(CMAKE_CUDA_FLAGS "${CMAKE_CUDA_FLAGS} --expt-relaxed-constexpr --expt-extended-lambda")

# Set target architecture
set(CMAKE_CUDA_ARCHITECTURES native)  # Automatically detect GPU architecture

# Enable CUDA in project
project(ProjectName LANGUAGES CXX CUDA)
```

Important CMake options:
- `CMAKE_CUDA_STANDARD`: Sets the CUDA C++ version
- `CMAKE_CUDA_ARCHITECTURES`: Sets target GPU architecture (varies by GPU generation)
- `--expt-relaxed-constexpr`: Allows `constexpr` functions to be used in device code
- `--expt-extended-lambda`: Enables lambda expressions with device qualifiers

Sources: [slides/moderncuda/CMakeLists.txt:1-31](), [slides/moderncuda/README.md:128-204]()

## CUDA Memory Model

CUDA has a complex memory hierarchy that developers must understand to optimize performance.

```mermaid
flowchart TD
    subgraph "CUDA Memory Hierarchy"
        CPU["CPU Memory"] <--> GM["Global Memory"]
        GM <--> L2["L2 Cache"]
        L2 <--> SM1["SM 1"]
        L2 <--> SM2["SM 2"]
        L2 <--> SM3["SM 3"]
        L2 <--> SMn["SM n"]
        
        SM1 --> Shared1["Shared Memory"]
        SM1 --> Reg1["Registers"]
        SM1 --> L11["L1 Cache"]
        
        subgraph "Special Memory Types"
            TM["Texture Memory"]
            CM["Constant Memory"]
        end
        
        GM <--> TM
        GM <--> CM
    end
```

### Memory Types

| Memory Type | Scope | Lifetime | Access Speed | Cache |
|-------------|-------|----------|--------------|-------|
| Global | All threads/blocks | Application | Slowest | Yes |
| Shared | All threads in block | Block | Fast | N/A |
| Registers | Thread only | Thread | Fastest | N/A |
| Texture | All threads/blocks | Application | Fast for 2D/3D access | Yes (specialized) |
| Constant | All threads/blocks | Application | Fast (read-only) | Yes |

### Memory Management in the Codebase

The course provides several wrapper classes to simplify CUDA memory management:

1. **CudaArray**: Base template class for managing 3D CUDA arrays
   ```cpp
   template <class T>
   struct CudaArray : DisableCopy {
       cudaArray *m_cuArray{};
       uint3 m_dim{};
       
       explicit CudaArray(uint3 const &_dim);
       void copyIn(T const *_data);
       void copyOut(T *_data);
       ~CudaArray();
   };
   ```

2. **CudaSurface**: Extends CudaArray with surface object functionality
   ```cpp
   template <class T>
   struct CudaSurface : CudaArray<T> {
       cudaSurfaceObject_t m_cuSuf{};
       
       explicit CudaSurface(uint3 const &_dim);
       CudaSurfaceAccessor<T> accessSurface() const;
       ~CudaSurface();
   };
   ```

3. **CudaTexture**: Extends CudaSurface with texture object functionality
   ```cpp
   template <class T>
   struct CudaTexture : CudaSurface<T> {
       cudaTextureObject_t m_cuTex{};
       
       explicit CudaTexture(uint3 const &_dim, Parameters const &_args = {});
       CudaTextureAccessor<T> accessTexture() const;
       ~CudaTexture();
   };
   ```

These classes provide RAII-compliant memory management, ensuring proper allocation and deallocation of CUDA resources.

Sources: [09/01_texture/08/CudaArray.cuh:12-141](), [slides/moderncuda/cudapp.cuh:48-113]()

## CUDA Kernel Programming

### Writing and Launching Kernels

Kernels are special functions that execute on the GPU and are declared with the `__global__` qualifier. They have void return type and are launched with a special syntax:

```cpp
// Kernel definition
__global__ void myKernel(int *data, int size) {
    int idx = blockIdx.x * blockDim.x + threadIdx.x;
    if (idx < size) {
        data[idx] *= 2;  // Double each element
    }
}

// Kernel launch
myKernel<<<numBlocks, threadsPerBlock>>>(d_data, dataSize);
```

The `<<<...>>>` syntax specifies the execution configuration:
- First parameter: Number of blocks (can be 1D, 2D, or 3D using dim3)
- Second parameter: Number of threads per block (can be 1D, 2D, or 3D using dim3)
- Optional third parameter: Shared memory size in bytes
- Optional fourth parameter: CUDA stream ID

Sources: [slides/moderncuda/main.cu:7-16](), [09/01_texture/08/main.cu:11-30]()

### Kernel Patterns in the Codebase

The repository contains several kernel patterns that demonstrate common CUDA programming techniques:

1. **Grid-Stride Pattern**: Process elements with thread indices larger than the grid size
   ```cpp
   __global__ void kernelFunction(float *data, int n) {
       int idx = blockIdx.x * blockDim.x + threadIdx.x;
       for (int i = idx; i < n; i += blockDim.x * gridDim.x) {
           // Process data[i]
       }
   }
   ```

2. **Per-Element Processing**: Each thread processes one array element
   ```cpp
   __global__ void kernelFunction(float *data, int n) {
       int idx = blockIdx.x * blockDim.x + threadIdx.x;
       if (idx < n) {
           // Process data[idx]
       }
   }
   ```

3. **Stencil Operations**: Access neighboring elements for computation
   ```cpp
   __global__ void stencilKernel(float *in, float *out, int n) {
       int idx = blockIdx.x * blockDim.x + threadIdx.x;
       if (idx > 0 && idx < n-1) {
           out[idx] = 0.25f * in[idx-1] + 0.5f * in[idx] + 0.25f * in[idx+1];
       }
   }
   ```

The course's fluid simulation code provides extensive examples of these patterns, particularly in the stencil operations for fluid dynamics calculations.

Sources: [09/01_texture/08/main.cu:44-61](), [09/01_texture/08/main.cu:111-124]()

## Advanced CUDA Features

### Texture Memory

Texture memory provides specialized caching for spatial data access patterns, making it ideal for applications like image processing and fluid simulation.

The codebase includes wrapper classes for texture memory:

```mermaid
classDiagram
    class DisableCopy {
        +DisableCopy()
    }
    class CudaArray~T~ {
        +cudaArray* m_cuArray
        +uint3 m_dim
        +CudaArray(uint3)
        +copyIn(T* data)
        +copyOut(T* data)
        +~CudaArray()
    }
    class CudaSurface~T~ {
        +cudaSurfaceObject_t m_cuSuf
        +CudaSurface(uint3)
        +accessSurface()
        +~CudaSurface()
    }
    class CudaTexture~T~ {
        +cudaTextureObject_t m_cuTex
        +CudaTexture(uint3, Parameters)
        +accessTexture()
        +~CudaTexture()
    }
    
    DisableCopy <|-- CudaArray
    CudaArray <|-- CudaSurface
    CudaSurface <|-- CudaTexture
```

The SmokeSim class in the codebase demonstrates how texture memory is used for fluid simulation:

```cpp
struct SmokeSim : DisableCopy {
    std::unique_ptr<CudaTexture<float4>> vel;      // Velocity field
    std::unique_ptr<CudaTexture<float>> clr;       // Color field
    std::unique_ptr<CudaTexture<float>> tmp;       // Temperature field
    // ...
};
```

Sources: [09/01_texture/08/CudaArray.cuh:93-141](), [09/01_texture/08/main.cu:231-267]()

### CUDA Streams

CUDA streams allow for concurrent execution of operations on the GPU. The codebase includes a CudaStream class that wraps CUDA stream functionality:

```cpp
struct CudaStream {
    // ...
    cudaStream_t get() const;
    void synchronize() const;
    CudaEvent event() const;
    void wait(CudaEvent const &event) const;
    // ...
};
```

Streams enable asynchronous operations and can improve performance by overlapping computation and data transfers.

Sources: [09/01_texture/08/CudaStream.cuh:10-105](), [slides/moderncuda/cudapp.cuh:468-548]()

### Error Handling

The course demonstrates robust error handling for CUDA operations using C++ exceptions and macros:

```cpp
#define CHECK_CUDA(expr) \
    do { \
        cudaError_t err = (expr); \
        if (err != cudaSuccess) [[unlikely]] { \
            ::cudapp::throwCudaError(err, __FILE__, __LINE__); \
        } \
    } while (0)
```

This macro checks the return value of CUDA API calls and throws an exception with detailed information if an error occurs.

Sources: [slides/moderncuda/cudapp.cuh:40-46](), [slides/cudagemm/cloth.cu:9-17]()

## Modern C++ Integration with CUDA

### C++20 Features in CUDA

The course shows how to use modern C++ with CUDA through compiler flags and proper configuration:

```cmake
set(CMAKE_CUDA_STANDARD 20)  # Use C++20 features in CUDA
set(CMAKE_CUDA_FLAGS "${CMAKE_CUDA_FLAGS} --expt-relaxed-constexpr --expt-extended-lambda")
```

Key C++20 features usable in CUDA (with appropriate flags):
- Constexpr functions in device code
- Lambda expressions with device annotations
- Template metaprogramming
- Some STL containers (if they meet device code constraints)

Sources: [slides/moderncuda/README.md:144-157](), [slides/moderncuda/CMakeLists.txt:3-6]()

### Lambda Expressions

The course demonstrates how to use lambda expressions in CUDA:

```cpp
auto device_lambda = [] __device__ (int i) {
    return i * 2;
};
```

The `__device__` qualifier ensures the lambda executes on the GPU. This requires the `--expt-extended-lambda` compiler flag.

Sources: [slides/moderncuda/README.md:173](), [slides/moderncuda/example/example.cu:21-23]()

### CUDA Limitations

While modern CUDA supports many C++ features, there are limitations:

- Not all STL containers work in device code
- Exceptions (`try`/`catch`/`throw`) aren't supported in device code
- Device code can't use I/O facilities like `std::cout`
- Dynamic polymorphism (virtual functions) may have performance implications

Sources: [slides/moderncuda/README.md:149-157]()

## Practical Example: Fluid Simulation

The course includes a fluid simulation implementation that demonstrates many CUDA programming concepts:

```mermaid
flowchart TD
    subgraph "SmokeSim Class Workflow"
        Init["Initialize Fields:\n- Velocity\n- Temperature\n- Color\n- Pressure"]
        Advect["advection()\nMove fields along velocity"]
        Project["projection()\nPressure solve for incompressibility"]
        Step["step()\nMain simulation loop"]
        
        Init --> Step
        Step --> Advect
        Step --> Project
        Advect --> Vel["vel, tmp, clr Textures"]
        Project --> Div["Divergence Calculation"]
        Div --> Solve["Poisson Equation Solver"]
        Solve --> SubG["Subgradient Calculation"]
    end
```

The SmokeSim class shows how CUDA is used for complex simulations:

1. **Memory Management**: Uses `CudaTexture` and `CudaSurface` for efficient data storage
2. **Kernel Organization**: Separates simulation into discrete steps (advection, projection)
3. **Algorithm Implementation**: Implements numerical methods using CUDA kernels

Key kernels include:
- `advect_kernel`: Moves fluid properties along the velocity field
- `divergence_kernel`: Computes the divergence of the velocity field
- `heatup_kernel`: Updates velocity based on temperature and color
- `subgradient_kernel`: Applies pressure gradient to enforce incompressibility

Sources: [09/01_texture/08/main.cu:231-362](), [09/01_texture/08/main.cu:11-30](), [09/01_texture/08/main.cu:63-81]()

## Conclusion

CUDA programming provides powerful tools for parallel computing on NVIDIA GPUs. The course demonstrates how to effectively use CUDA with modern C++ features, emphasizing:

1. Understanding the CUDA execution model (host/device functions, thread hierarchy)
2. Managing GPU memory efficiently with appropriate abstractions
3. Implementing parallel algorithms using CUDA kernels
4. Integrating modern C++ features with CUDA programming
5. Building complex applications like fluid simulations

For more information on specific CUDA applications, see:
- [CUDA Smoke Simulation](#5.2)
- [CUDA Texture and Surface Access](#5.3)
- [Stencil Operations with CUDA](#5.4)

Sources: [slides/moderncuda/README.md:1-10](), [09/01_texture/08/main.cu:231-324]()

---

