<!-- source: DeepWiki mcp.deepwiki.com · repo halide/Halide · page 7 Runtime System · fetched 2026-11-17 -->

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

