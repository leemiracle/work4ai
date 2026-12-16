<!-- source: DeepWiki mcp.deepwiki.com · repo numba/numba · page 5 CUDA GPU Support · fetched 2026-11-17 -->

# CUDA GPU Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/numba-white-icon-rgb.svg](docs/_static/numba-white-icon-rgb.svg)
- [docs/source/cuda-reference/kernel.rst](docs/source/cuda-reference/kernel.rst)
- [docs/source/cuda/cuda_array_interface.rst](docs/source/cuda/cuda_array_interface.rst)
- [docs/source/cuda/external-memory.rst](docs/source/cuda/external-memory.rst)
- [numba/cuda/api.py](numba/cuda/api.py)
- [numba/cuda/codegen.py](numba/cuda/codegen.py)
- [numba/cuda/compiler.py](numba/cuda/compiler.py)
- [numba/cuda/cudadecl.py](numba/cuda/cudadecl.py)
- [numba/cuda/cudadrv/devicearray.py](numba/cuda/cudadrv/devicearray.py)
- [numba/cuda/cudadrv/driver.py](numba/cuda/cudadrv/driver.py)
- [numba/cuda/cudaimpl.py](numba/cuda/cudaimpl.py)
- [numba/cuda/decorators.py](numba/cuda/decorators.py)
- [numba/cuda/device_init.py](numba/cuda/device_init.py)
- [numba/cuda/dispatcher.py](numba/cuda/dispatcher.py)
- [numba/cuda/simulator/kernelapi.py](numba/cuda/simulator/kernelapi.py)
- [numba/cuda/stubs.py](numba/cuda/stubs.py)
- [numba/cuda/target.py](numba/cuda/target.py)
- [numba/cuda/tests/cudadrv/test_linker.py](numba/cuda/tests/cudadrv/test_linker.py)
- [numba/cuda/tests/cudapy/test_atomics.py](numba/cuda/tests/cudapy/test_atomics.py)
- [numba/cuda/tests/cudapy/test_cuda_array_interface.py](numba/cuda/tests/cudapy/test_cuda_array_interface.py)
- [numba/cuda/tests/cudapy/test_dispatcher.py](numba/cuda/tests/cudapy/test_dispatcher.py)
- [numba/cuda/tests/cudapy/test_inspect.py](numba/cuda/tests/cudapy/test_inspect.py)
- [numba/cuda/tests/cudapy/test_intrinsics.py](numba/cuda/tests/cudapy/test_intrinsics.py)
- [numba/cuda/tests/cudapy/test_ipc.py](numba/cuda/tests/cudapy/test_ipc.py)
- [numba/cuda/tests/cudapy/test_operator.py](numba/cuda/tests/cudapy/test_operator.py)
- [numba/cuda/tests/cudapy/test_optimization.py](numba/cuda/tests/cudapy/test_optimization.py)

</details>



This document describes Numba's CUDA GPU compilation and runtime system. It covers the architecture for compiling Python functions to PTX/cubin code, managing GPU memory, launching kernels, and providing device interoperability through the CUDA Array Interface.

For specific CUDA compilation details, see [CUDA Compilation System](#5.1). For memory management internals, see [CUDA Memory Management](#5.3). For writing CUDA kernels, see [CUDA Kernel Programming](#5.4).

---

## System Overview

Numba's CUDA support enables users to write GPU kernels and device functions in Python using the `@cuda.jit` decorator. The system compiles Python code to PTX (Parallel Thread Execution) or LTO-IR (Link-Time Optimization Intermediate Representation), manages GPU memory through a sophisticated memory management layer, and provides interoperability with other GPU libraries via the CUDA Array Interface.

The CUDA target is a complete alternate compilation path from Numba's CPU target, with its own type system, calling conventions, and code generation pipeline.

**Key Components:**
- **Decorators**: `@cuda.jit` for marking GPU code, supporting both kernels and device functions [numba/cuda/decorators.py:14-55]().
- **Compilation Pipeline**: `CUDACompiler` defines the pipeline for generating PTX/cubin via NVVM [numba/cuda/compiler.py:119-149]().
- **Dispatcher**: `CUDADispatcher` manages kernel specialization and launch configuration [numba/cuda/dispatcher.py:576-616]().
- **Driver Wrapper**: `Driver` class (singleton) abstracting CUDA driver API calls [numba/cuda/cudadrv/driver.py:212-226]().
- **Memory Management**: `DeviceNDArray` provides a NumPy-like interface for GPU allocations [numba/cuda/cudadrv/devicearray.py:62-117]().

Sources: [numba/cuda/decorators.py:14-175](), [numba/cuda/compiler.py:119-209](), [numba/cuda/dispatcher.py:41-99](), [numba/cuda/cudadrv/driver.py:212-226]()

---

## CUDA Subsystem Architecture

The following diagram maps high-level system components to their implementation entities in the codebase.

### System Architecture Diagram
```mermaid
graph TB
    subgraph "User Layer"
        ["@cuda.jit decorator"] -- "numba/cuda/decorators.py:14" --> DECORATOR["jit()"]
        ["cuda.to_device()"] -- "numba/cuda/api.py:97" --> USERAPI["to_device()"]
    end
    
    subgraph "Dispatcher Layer"
        ["CUDADispatcher"] -- "numba/cuda/dispatcher.py:576" --> CUDADISP["CUDADispatcher"]
        ["_Kernel"] -- "numba/cuda/dispatcher.py:41" --> KERNEL["_Kernel"]
        ["_LaunchConfiguration"] -- "numba/cuda/dispatcher.py:514" --> LAUNCHCFG["_LaunchConfiguration"]
    end
    
    subgraph "Compilation System"
        ["CUDACompiler"] -- "numba/cuda/compiler.py:119" --> CUDACOMP["CUDACompiler"]
        ["CUDATargetContext"] -- "numba/cuda/target.py:67" --> CUDATARGET["CUDATargetContext"]
        ["CUDACodeLibrary"] -- "numba/cuda/codegen.py:55" --> CODELIB["CUDACodeLibrary"]
        ["nvvm.compile_ir"] -- "numba/cuda/cudadrv/nvvm.py" --> NVVM["NVVM Compiler"]
    end
    
    subgraph "Driver & Runtime"
        ["Driver (singleton)"] -- "numba/cuda/cudadrv/driver.py:212" --> DRIVER["Driver"]
        ["Device"] -- "numba/cuda/cudadrv/driver.py:547" --> DEVICE["Device"]
        ["Context"] -- "numba/cuda/cudadrv/devices.py" --> CONTEXT["get_context()"]
    end
    
    subgraph "Memory Management"
        ["DeviceNDArray"] -- "numba/cuda/cudadrv/devicearray.py:62" --> DEVARRAY["DeviceNDArrayBase"]
        ["Memory Manager"] -- "numba/cuda/cudadrv/driver.py:709" --> MEMMGR["BaseCUDAMemoryManager"]
        ["MemoryPointer"] -- "numba/cuda/cudadrv/driver.py" --> MEMPTR["MemoryPointer"]
    end
    
    subgraph "Interoperability"
        ["CUDA Array Interface"] -- "numba/cuda/cudadrv/devicearray.py:120" --> CAI["__cuda_array_interface__"]
        ["IPC Support"] -- "numba/cuda/cudadrv/driver.py" --> IPC["IpcHandle"]
    end
    
    DECORATOR --> CUDADISP
    CUDADISP --> KERNEL
    CUDADISP --> LAUNCHCFG
    
    KERNEL --> CUDACOMP
    CUDACOMP --> CUDATARGET
    CUDATARGET --> CODELIB
    CODELIB --> NVVM
    
    LAUNCHCFG --> DRIVER
    DRIVER --> DEVICE
    DEVICE --> CONTEXT
    
    USERAPI --> DEVARRAY
    DEVARRAY --> MEMMGR
    MEMMGR --> MEMPTR
    
    DEVARRAY --> CAI
    DEVARRAY --> IPC
    
    NVVM --> CODELIB
    CODELIB --> KERNEL
```

**Description**: The CUDA subsystem is organized into layers. User code interacts through decorators and API functions. The dispatcher manages kernel compilation and launch configuration. The compilation system generates PTX/cubin code via NVVM. The driver layer wraps CUDA driver API calls. Memory management handles device allocations and provides interoperability.

Sources: [numba/cuda/decorators.py:14-175](), [numba/cuda/dispatcher.py:576-800](), [numba/cuda/compiler.py:119-209](), [numba/cuda/codegen.py:55-109](), [numba/cuda/cudadrv/driver.py:212-475](), [numba/cuda/cudadrv/devicearray.py:62-117]()

---

## Compilation Pipeline Flow

The CUDA compilation pipeline translates Python functions into executable GPU code through several intermediate stages.

### Pipeline Stage Diagram
```mermaid
graph LR
    subgraph "Frontend"
        PY["Python Function"] --> DISP["CUDADispatcher<br/>.compile()"]
        DISP --> COMP["CUDACompiler<br/>compiler.py:119"]
    end
    
    subgraph "CUDA Lowering"
        COMP --> CREATELIB["CreateLibrary pass<br/>compiler.py:96"]
        CREATELIB --> LOWER["NativeLowering<br/>to LLVM IR"]
        LOWER --> BACKEND["CUDABackend<br/>compiler.py:68"]
    end
    
    subgraph "Code Generation"
        BACKEND --> WRAP["Kernel Wrapper<br/>target.py:149"]
        WRAP --> NVVMIR["LLVM IR Modules"]
        NVVMIR --> NVVMCOMP["NVVM Compilation<br/>nvvm.compile_ir()"]
        NVVMCOMP --> PTX["PTX Code"]
    end
    
    subgraph "Linking"
        PTX --> LINKER["Linker<br/>driver.Linker"]
        LINKER --> CUBIN["Cubin Binary"]
        CUBIN --> MODULE["CUDAModule<br/>ctx.create_module_image()"]
        MODULE --> CUFUNC["CUfunction Handle"]
    end
```

**Description**: CUDA compilation starts with a Python function, performs type inference, and enters the `CUDACompiler` pipeline [numba/cuda/compiler.py:119-149](). It lowers to LLVM IR, wraps the device function in a kernel entry point [numba/cuda/target.py:149-183](), compiles to PTX via NVVM [numba/cuda/codegen.py:127-154](), and links with any external code to produce a cubin binary loaded as a `CUfunction` [numba/cuda/codegen.py:201-224]().

Sources: [numba/cuda/compiler.py:152-209](), [numba/cuda/target.py:149-183](), [numba/cuda/codegen.py:127-199]()

---

## Driver and Context Management

The CUDA driver layer provides a Python interface to the CUDA Driver API. The `Driver` class is a singleton that lazily initializes and wraps driver functions [numba/cuda/cudadrv/driver.py:212-226]().

### Driver Initialization

The `Driver` singleton manages CUDA initialization. It locates the driver library using `locate_driver_and_loader()` [numba/cuda/cudadrv/driver.py:101-141]() and initializes it via `cuInit(0)` during the first call to `ensure_initialized()` [numba/cuda/cudadrv/driver.py:243-262]().

**Driver API Access**: All CUDA driver functions are accessed through the `driver` singleton. Numba supports both standard ctypes-based bindings and the NVIDIA Python binding controlled by `config.CUDA_USE_NVIDIA_BINDING` [numba/cuda/cudadrv/driver.py:40-48]().

**Device Management**: The `Device` class represents a CUDA device [numba/cuda/cudadrv/driver.py:547-707](). It owns its primary context, which is lazily created and retained on first access [numba/cuda/cudadrv/driver.py:661-683]().

Sources: [numba/cuda/cudadrv/driver.py:212-707]()

---

## Memory Management Architecture

Memory management in Numba CUDA is handled through a system of pointers and managers. The primary interface for users is `DeviceNDArray` [numba/cuda/cudadrv/devicearray.py:62]().

### Allocation Strategy

When a `DeviceNDArray` is created, it requests memory from the active context [numba/cuda/cudadrv/devicearray.py:98-113](). Numba supports several allocation types:
- **Device Memory**: Allocated via `device_array()` [numba/cuda/api.py:137-145]().
- **Managed Memory**: Unified memory accessible by CPU and GPU, allocated via `managed_array()` [numba/cuda/api.py:149-175]().
- **Pinned Memory**: Pagelocked host memory, allocated via `pinned_array()` [numba/cuda/api.py:179-191]().

### Memory Manager Plugin System

Numba supports pluggable memory managers via the `BaseCUDAMemoryManager` interface [numba/cuda/cudadrv/driver.py:709-823](). This allows users to implement custom caching or allocation strategies.

Sources: [numba/cuda/api.py:97-247](), [numba/cuda/cudadrv/devicearray.py:62-117](), [numba/cuda/cudadrv/driver.py:709-823]()

---

## DeviceNDArray and Interoperability

`DeviceNDArray` is the GPU-side equivalent of a NumPy ndarray. It maintains metadata (shape, strides, dtype) and a `gpu_data` pointer [numba/cuda/cudadrv/devicearray.py:62-117]().

### CUDA Array Interface (CAI)

To facilitate zero-copy data exchange with other GPU libraries (like CuPy or PyTorch), `DeviceNDArray` implements the `__cuda_array_interface__` [numba/cuda/cudadrv/devicearray.py:119-139]().

| Key | Description |
|-----|-------------|
| `shape` | Tuple of dimension sizes [numba/cuda/cudadrv/devicearray.py:133]() |
| `data` | 2-tuple of (pointer, read_only_flag) [numba/cuda/cudadrv/devicearray.py:135]() |
| `typestr` | NumPy-style type string [numba/cuda/cudadrv/devicearray.py:136]() |
| `stream` | Associated CUDA stream handle [numba/cuda/cudadrv/devicearray.py:137]() |

Sources: [numba/cuda/cudadrv/devicearray.py:119-139](), [numba/cuda/api.py:22-85]()

---

## Kernel Execution Model

### CUDADispatcher and _Kernel

The `@cuda.jit` decorator returns a `CUDADispatcher` [numba/cuda/decorators.py:119](). When called, the dispatcher performs type inference and retrieves or compiles a specialized `_Kernel` object [numba/cuda/dispatcher.py:41-99]().

**Specialization**: `_Kernel` instances are compiled for specific argument types. The compilation result is a `CUDACodeLibrary` containing the PTX and eventually a `CUfunction` handle for the device [numba/cuda/dispatcher.py:123-134]().

### Launch Configuration

Kernels are launched using the bracket syntax `kernel[griddim, blockdim](*args)`. This configuration is captured by a `_LaunchConfiguration` object [numba/cuda/dispatcher.py:514](), which sets the grid dimensions, block dimensions, stream, and shared memory size for the subsequent call.

Sources: [numba/cuda/dispatcher.py:41-142](), [numba/cuda/dispatcher.py:514-574](), [numba/cuda/decorators.py:14-175]()

---

## Inspection and Debugging

Numba provides several tools to inspect the generated code at various stages of the compilation pipeline:

- **inspect_llvm()**: Returns the LLVM IR for the kernel [numba/cuda/dispatcher.py:234-238]().
- **inspect_asm()**: Returns the PTX assembly [numba/cuda/dispatcher.py:240-252]().
- **inspect_sass()**: Returns the SASS (Shader Assembly) using `nvdisasm` [numba/cuda/dispatcher.py:254-260]().
- **inspect_types()**: Provides a type-annotated version of the source code [numba/cuda/dispatcher.py:262-265]().

Sources: [numba/cuda/dispatcher.py:234-265](), [numba/cuda/codegen.py:16-53]()

---

