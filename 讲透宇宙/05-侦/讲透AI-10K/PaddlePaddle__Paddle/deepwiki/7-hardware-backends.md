<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · page 7 Hardware Backends · fetched 2026-11-19 -->

# Hardware Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/cinn.cmake](cmake/cinn.cmake)
- [cmake/cinn/core.cmake](cmake/cinn/core.cmake)
- [cmake/cudnn.cmake](cmake/cudnn.cmake)
- [cmake/external/pocketfft.cmake](cmake/external/pocketfft.cmake)
- [cmake/external/xpu.cmake](cmake/external/xpu.cmake)
- [cmake/generic.cmake](cmake/generic.cmake)
- [cmake/inference_lib.cmake](cmake/inference_lib.cmake)
- [cmake/python_module.cmake](cmake/python_module.cmake)
- [paddle/cinn/CMakeLists.txt](paddle/cinn/CMakeLists.txt)
- [paddle/fluid/distributed/CMakeLists.txt](paddle/fluid/distributed/CMakeLists.txt)
- [paddle/fluid/distributed/common/CMakeLists.txt](paddle/fluid/distributed/common/CMakeLists.txt)
- [paddle/fluid/distributed/common/afs_wrapper.cc](paddle/fluid/distributed/common/afs_wrapper.cc)
- [paddle/fluid/distributed/common/afs_wrapper.h](paddle/fluid/distributed/common/afs_wrapper.h)
- [paddle/fluid/distributed/ps/table/accessor.h](paddle/fluid/distributed/ps/table/accessor.h)
- [paddle/fluid/distributed/ps/table/depends/rocksdb_wrapper.h](paddle/fluid/distributed/ps/table/depends/rocksdb_wrapper.h)
- [paddle/fluid/framework/ir/fc_fuse_pass.cc](paddle/fluid/framework/ir/fc_fuse_pass.cc)
- [paddle/fluid/pybind/reader_py.cc](paddle/fluid/pybind/reader_py.cc)
- [paddle/phi/api/profiler/profiler.cc](paddle/phi/api/profiler/profiler.cc)
- [paddle/phi/backends/dynload/dynamic_loader.cc](paddle/phi/backends/dynload/dynamic_loader.cc)
- [paddle/phi/backends/dynload/nvtx.h](paddle/phi/backends/dynload/nvtx.h)
- [paddle/phi/backends/xpu/xpu3_op_list.cc](paddle/phi/backends/xpu/xpu3_op_list.cc)
- [paddle/phi/core/platform/CMakeLists.txt](paddle/phi/core/platform/CMakeLists.txt)
- [paddle/phi/core/platform/device/xpu/xpu_profiler.cc](paddle/phi/core/platform/device/xpu/xpu_profiler.cc)
- [paddle/phi/core/platform/device/xpu/xpu_profiler.h](paddle/phi/core/platform/device/xpu/xpu_profiler.h)
- [paddle/phi/core/platform/profiler.cc](paddle/phi/core/platform/profiler.cc)
- [paddle/phi/core/platform/profiler_helper.h](paddle/phi/core/platform/profiler_helper.h)
- [paddle/phi/kernels/xpu/activation_grad_kernel.cc](paddle/phi/kernels/xpu/activation_grad_kernel.cc)
- [paddle/phi/kernels/xpu/activation_kernel.cc](paddle/phi/kernels/xpu/activation_kernel.cc)
- [paddle/phi/kernels/xpu/stack_grad_kernel.cc](paddle/phi/kernels/xpu/stack_grad_kernel.cc)
- [python/env_dict.py.in](python/env_dict.py.in)
- [python/paddle/_typing/device_like.py](python/paddle/_typing/device_like.py)
- [python/paddle/base/framework.py](python/paddle/base/framework.py)
- [python/paddle/base/reader.py](python/paddle/base/reader.py)
- [python/paddle/io/dataloader/dataloader_iter.py](python/paddle/io/dataloader/dataloader_iter.py)
- [python/paddle/io/reader.py](python/paddle/io/reader.py)
- [python/setup.py.in](python/setup.py.in)
- [setup.py](setup.py)
- [test/ir/pir/test_if_api.py](test/ir/pir/test_if_api.py)
- [test/legacy_test/test_pool_max_op.py](test/legacy_test/test_pool_max_op.py)
- [test/legacy_test/test_py_reader_combination.py](test/legacy_test/test_py_reader_combination.py)
- [test/xpu/test_activation_op_xpu.py](test/xpu/test_activation_op_xpu.py)
- [test/xpu/test_stack_op_xpu.py](test/xpu/test_stack_op_xpu.py)
- [tools/xpu/pack_paddle_dependence.sh](tools/xpu/pack_paddle_dependence.sh)

</details>



## Purpose and Scope

This document describes PaddlePaddle's hardware backend system, which provides an abstraction layer for executing operations on different hardware accelerators and processors. The system enables PaddlePaddle to run on CPUs, NVIDIA GPUs, Baidu Kunlun XPUs, AMD ROCm devices, and custom hardware through a unified interface.

For information about kernel implementations for specific operations, see [Operator System](#2.1). For distributed training across multiple devices, see [Distributed Training](#5).

---

## Architecture Overview

PaddlePaddle's hardware backend system consists of multiple layers that abstract hardware differences while allowing backend-specific optimizations.

```mermaid
graph TB
    subgraph "User API Layer"
        PyAPI["Python API<br/>paddle.Tensor operations"]
    end
    
    subgraph "Kernel Dispatch Layer"
        KernelFactory["phi::KernelFactory<br/>Kernel registry and selection"]
        KernelKey["phi::KernelKey<br/>(backend, dtype, layout)"]
    end
    
    subgraph "Device Context Layer"
        DeviceContext["phi::DeviceContext<br/>Abstract base"]
        CPUContext["phi::CPUContext"]
        GPUContext["phi::GPUContext"]
        XPUContext["phi::XPUContext"]
        CustomContext["phi::CustomContext"]
    end
    
    subgraph "Hardware Libraries"
        CPULIB["OneDNN, MKL<br/>OpenBLAS"]
        GPULIB["CUDA Runtime<br/>cuDNN, cuBLAS"]
        XPULIB["XPU Runtime<br/>XHPC, XDNN"]
        ROCMLIB["ROCm Runtime<br/>MIOpen, rocBLAS"]
    end
    
    subgraph "Dynamic Loader"
        DynLoad["phi::dynload<br/>Library discovery"]
    end
    
    PyAPI --> KernelFactory
    KernelFactory --> KernelKey
    KernelKey --> DeviceContext
    
    DeviceContext --> CPUContext
    DeviceContext --> GPUContext
    DeviceContext --> XPUContext
    DeviceContext --> CustomContext
    
    CPUContext --> CPULIB
    GPUContext --> GPULIB
    XPUContext --> XPULIB
    CustomContext --> ROCMLIB
    
    DynLoad -.loads.-> CPULIB
    DynLoad -.loads.-> GPULIB
    DynLoad -.loads.-> XPULIB
    DynLoad -.loads.-> ROCMLIB
```

**Sources:** [paddle/phi/backends/dynload/dynamic_loader.cc:148-413](), [CMakeLists.txt:46-126]()

---

## Supported Hardware Platforms

PaddlePaddle supports execution on multiple hardware backends, each with different capabilities and optimization libraries.

### Platform Support Matrix

| Backend | Device Type | Build Flag | Primary Libraries |
|---------|-------------|------------|-------------------|
| CPU | x86_64, ARM | Default | OneDNN, MKL, OpenBLAS |
| NVIDIA GPU | CUDA-capable GPUs | `WITH_GPU=ON` | CUDA, cuDNN, cuBLAS, TensorRT |
| Baidu Kunlun XPU | XPU accelerators | `WITH_XPU=ON` | XRE, XHPC, XCCL, XFT |
| AMD ROCm | ROCm-capable GPUs | `WITH_ROCM=ON` | ROCm, MIOpen, rocBLAS |
| Graphcore IPU | IPU processors | `WITH_IPU=ON` | Poplar SDK |
| Custom Devices | Vendor-specific | `WITH_CUSTOM_DEVICE=ON` | Plugin interface |

**Sources:** [CMakeLists.txt:50-65](), [cmake/external/xpu.cmake:15-17]()

---

## Build Configuration System

The build system uses CMake to detect, configure, and link hardware-specific libraries based on compile-time flags.

### CMake Hardware Detection Flow

```mermaid
graph TD
    Start["CMake Configuration"]
    
    CheckGPU{"WITH_GPU?"}
    CheckXPU{"WITH_XPU?"}
    CheckROCM{"WITH_ROCM?"}
    
    FindCUDA["find_package(CUDA)<br/>Enable CUDA language"]
    FindXPU["Include cmake/external/xpu.cmake<br/>Download XPU libraries"]
    FindROCM["Detect ROCm installation<br/>Set ROCm paths"]
    
    ConfigCUDA["Set CUDA flags<br/>CUDA_USE_STATIC_CUDA_RUNTIME"]
    ConfigXPU["Set XPU_XRE_BASE_VERSION<br/>XPU_XHPC_BASE_DATE"]
    ConfigROCM["Set ROCM_PATH<br/>HIP compiler"]
    
    GenFiles["Generate version files<br/>env_dict.py"]
    BuildKernels["Compile kernels for<br/>enabled backends"]
    LinkLibs["Link backend libraries"]
    
    Start --> CheckGPU
    Start --> CheckXPU
    Start --> CheckROCM
    
    CheckGPU -->|Yes| FindCUDA
    CheckGPU -->|No| GenFiles
    
    CheckXPU -->|Yes| FindXPU
    CheckXPU -->|No| GenFiles
    
    CheckROCM -->|Yes| FindROCM
    CheckROCM -->|No| GenFiles
    
    FindCUDA --> ConfigCUDA
    FindXPU --> ConfigXPU
    FindROCM --> ConfigROCM
    
    ConfigCUDA --> GenFiles
    ConfigXPU --> GenFiles
    ConfigROCM --> GenFiles
    
    GenFiles --> BuildKernels
    BuildKernels --> LinkLibs
```

**Sources:** [CMakeLists.txt:88-126](), [cmake/external/xpu.cmake:1-423]()

### XPU Build Configuration Example

The XPU backend demonstrates the complexity of hardware backend configuration:

```mermaid
graph LR
    subgraph "Environment Detection"
        Platform["Detect OS<br/>(Ubuntu/CentOS/ARM)"]
        EnvVars["Check XPU_LIB_ROOT<br/>environment variable"]
    end
    
    subgraph "Library URLs"
        XREURL["XPU_XRE_URL<br/>Runtime Engine"]
        XHPCURL["XPU_XHPC_URL<br/>High-Perf Computing"]
        XCCLURL["XPU_XCCL_URL<br/>Collective Comm"]
        XFTURL["XPU_XFT_URL<br/>XFT Library"]
    end
    
    subgraph "Download & Extract"
        Download["ExternalProject_Add<br/>Download archives"]
        Extract["Extract to<br/>THIRD_PARTY_PATH/xpu"]
    end
    
    subgraph "Library Targets"
        XPUAPI["libxpuapi.so"]
        XPURT["libxpurt.so"]
        XBLAS["libxpu_blas.so"]
        XPUDNN["libxpu_dnn.so"]
        BKCL["libbkcl.so (if WITH_XPU_BKCL)"]
    end
    
    Platform --> XREURL
    Platform --> XHPCURL
    Platform --> XCCLURL
    EnvVars -.override.-> XREURL
    
    XREURL --> Download
    XHPCURL --> Download
    XCCLURL --> Download
    XFTURL --> Download
    
    Download --> Extract
    
    Extract --> XPUAPI
    Extract --> XPURT
    Extract --> XBLAS
    Extract --> XPUDNN
    Extract --> BKCL
```

**Key Configuration Variables:**

- `XPU_XRE_BASE_VERSION`: XPU Runtime Engine version (e.g., "5.7.0.0" for XRE5)
- `XPU_XHPC_BASE_DATE`: High-Performance Computing library date (e.g., "dev/20251106")
- `XPU_XCCL_BASE_VERSION`: Collective communication library version
- `WITH_XPU_XRE5`: Enable XPU Runtime Engine 5 support
- `WITH_XPU_XFT`: Enable XPU XFT (transformer) library
- `WITH_XPU_FFT`: Enable XPU FFT operations

**Sources:** [cmake/external/xpu.cmake:37-412](), [python/env_dict.py.in:67-97]()

---

## Dynamic Library Loading

PaddlePaddle dynamically loads hardware libraries at runtime using a three-tier search strategy to maximize flexibility and compatibility.

### Library Search Strategy

```mermaid
graph TD
    Start["GetDsoHandleFromSearchPath"]
    
    Priority1["Priority 1: User-Specified Path<br/>GetDsoHandleFromSpecificPath<br/>(FLAGS_cuda_dir, FLAGS_xpu_dir, etc.)"]
    
    Priority2["Priority 2: System Default Paths<br/>GetDsoHandleFromDefaultPath<br/>(LD_LIBRARY_PATH, /usr/local/lib)"]
    
    Priority3["Priority 3: Extra Paths<br/>Hardcoded fallback paths<br/>(e.g., /usr/local/cuda/lib64)"]
    
    Check1{"Library found?"}
    Check2{"Library found?"}
    Check3{"Library found?"}
    
    Success["Return dso_handle"]
    Error["Log error or throw<br/>PreconditionNotMet"]
    
    Start --> Priority1
    Priority1 --> Check1
    
    Check1 -->|Yes| Success
    Check1 -->|No| Priority2
    
    Priority2 --> Check2
    Check2 -->|Yes| Success
    Check2 -->|No| Priority3
    
    Priority3 --> Check3
    Check3 -->|Yes| Success
    Check3 -->|No| Error
```

**Key Functions:**

- `GetDsoHandleFromSearchPath()`: Main entry point for library loading [paddle/phi/backends/dynload/dynamic_loader.cc:325-413]()
- `GetDsoHandleFromSpecificPath()`: Searches in user-configured paths [paddle/phi/backends/dynload/dynamic_loader.cc:233-250]()
- `GetDsoHandleFromDefaultPath()`: Searches system library paths [paddle/phi/backends/dynload/dynamic_loader.cc:280-313]()

### Backend-Specific Library Loading

Each hardware backend has dedicated loader functions:

| Backend | Function | Libraries Loaded |
|---------|----------|------------------|
| CUDA | `GetCublasDsoHandle()` | libcublas, libcublasLt |
| CUDA | `GetCudnnDsoHandle()` | libcudnn |
| CUDA | `GetNcclDsoHandle()` | libnccl |
| CUDA | `GetCurandDsoHandle()` | libcurand |
| TensorRT | `GetTensorRtDsoHandle()` | libnvinfer |

**Configuration Flags:**

- `FLAGS_cudnn_dir`: Path to cuDNN library
- `FLAGS_cuda_dir`: Path to CUDA toolkit
- `FLAGS_tensorrt_dir`: Path to TensorRT installation
- `FLAGS_nccl_dir`: Path to NCCL library

**Sources:** [paddle/phi/backends/dynload/dynamic_loader.cc:415-700](), [paddle/common/flags.h:35-49]()

---

## Device Context and Execution

The `DeviceContext` hierarchy provides a unified interface for managing device-specific resources and executing operations.

### DeviceContext Class Hierarchy

```mermaid
graph TD
    DeviceContextBase["phi::DeviceContext<br/>Abstract base class"]
    
    CPUContext["phi::CPUContext<br/>CPU execution context"]
    GPUContext["phi::GPUContext<br/>CUDA stream management"]
    XPUContext["phi::XPUContext<br/>XPU stream management"]
    CustomContext["phi::CustomContext<br/>Plugin device context"]
    
    Allocator["phi::Allocator<br/>Memory allocation"]
    StreamManagement["Stream Management<br/>Async execution"]
    
    DeviceContextBase --> CPUContext
    DeviceContextBase --> GPUContext
    DeviceContextBase --> XPUContext
    DeviceContextBase --> CustomContext
    
    CPUContext --> Allocator
    GPUContext --> Allocator
    XPUContext --> Allocator
    CustomContext --> Allocator
    
    GPUContext --> StreamManagement
    XPUContext --> StreamManagement
    CustomContext --> StreamManagement
```

**Key Methods:**

- `Alloc<T>(DenseTensor*)`: Allocate memory for tensor on device
- `Wait()`: Synchronize device execution
- `Stream()`: Get device execution stream
- `GetPlace()`: Return device placement information

**Sources:** [paddle/phi/core/platform/device_context.cc:1-500]()

### Device-Specific Resources

Each backend manages different types of resources:

| Backend | Key Resources | Management Classes |
|---------|---------------|-------------------|
| CPU | Thread pools, OneDNN primitives | `CPUContext` |
| GPU | CUDA streams, cuBLAS handles, cuDNN handles | `GPUContext`, `CUDADeviceContext` |
| XPU | XPU streams, XDNN contexts | `XPUContext` |
| Custom | Plugin-defined resources | `CustomContext` |

**Sources:** [paddle/phi/core/platform/device_context.cc]()

---

## XPU Backend: Detailed Implementation

The Baidu Kunlun XPU backend exemplifies PaddlePaddle's hardware backend architecture. XPU is an AI accelerator requiring multiple specialized libraries.

### XPU Library Stack

```mermaid
graph TB
    subgraph "Application Layer"
        UserCode["PaddlePaddle Operations"]
    end
    
    subgraph "Phi Kernel Layer"
        XPUKernels["phi::kernels::xpu::*"]
    end
    
    subgraph "XPU Library Layer"
        XRE["XRE - XPU Runtime Engine<br/>libxpuapi.so, libxpurt.so<br/>Device management, memory"]
        XHPC["XHPC - High-Performance Computing<br/>libxpu_blas.so, libxpu_dnn.so<br/>BLAS, DNN operators"]
        XCCL["XCCL - Collective Communication<br/>libbkcl.so<br/>AllReduce, AllGather, etc."]
        XFT["XFT - Transformer Library<br/>libxft.so<br/>Optimized transformer ops"]
        XPUFFT["XPU FFT - Fast Fourier Transform<br/>libcufft.so<br/>FFT operations"]
    end
    
    subgraph "Hardware"
        XPU3["XPU Hardware<br/>(Kunlun AI Accelerator)"]
    end
    
    UserCode --> XPUKernels
    XPUKernels --> XRE
    XPUKernels --> XHPC
    XPUKernels --> XCCL
    XPUKernels --> XFT
    XPUKernels --> XPUFFT
    
    XRE --> XPU3
    XHPC --> XPU3
    XCCL --> XPU3
    XFT --> XPU3
    XPUFFT --> XPU3
```

**Library Versions (Configurable):**

- **XRE**: Runtime environment (v4.32.0.1 for XRE4, v5.7.0.0 for XRE5)
- **XHPC**: High-performance computing primitives
- **XCCL**: Collective communication (v3.0.3.4 for XRE5)
- **XFT**: Transformer-optimized operations (optional, `WITH_XPU_XFT`)
- **FFT**: Fast Fourier Transform operations (optional, `WITH_XPU_FFT`)

**Sources:** [cmake/external/xpu.cmake:21-412](), [python/setup.py.in:94-110]()

### XPU Operation Support

PaddlePaddle tracks which operations are supported on XPU hardware through a registry system:

```mermaid
graph LR
    subgraph "Registration"
        GetKL3Ops["get_kl3_ops()<br/>Returns XPUOpMap"]
        XPUOpMap["XPUOpMap<br/>std::unordered_map"]
        XPUKernelSet["XPUKernelSet<br/>Supported data types"]
    end
    
    subgraph "Operation Query"
        IsSupported["is_support_op_name()<br/>Check if op supported"]
        GetSupportedTypes["get_op_support_types()<br/>Get supported dtypes"]
    end
    
    subgraph "Supported Data Types"
        FP32["FLOAT32"]
        FP16["FLOAT16"]
        BF16["BFLOAT16"]
        INT32["INT32"]
        INT64["INT64"]
    end
    
    GetKL3Ops --> XPUOpMap
    XPUOpMap --> XPUKernelSet
    XPUKernelSet --> FP32
    XPUKernelSet --> FP16
    XPUKernelSet --> BF16
    XPUKernelSet --> INT32
    XPUKernelSet --> INT64
    
    XPUOpMap --> IsSupported
    XPUOpMap --> GetSupportedTypes
```

**Example Operations Supported on XPU3:**

| Operation Category | Example Operations | Supported Types |
|-------------------|-------------------|-----------------|
| Activations | `relu`, `gelu`, `sigmoid`, `tanh` | FP32, FP16, BF16 |
| Matrix Operations | `matmul`, `bmm`, `fc_xpu` | FP32, FP16, BF16 |
| Collective Comms | `all_reduce`, `all_gather`, `broadcast` | FP32, FP16, BF16, INT32, INT64 |
| Convolutions | `conv2d`, `conv3d`, `depthwise_conv2d` | FP32, FP16, BF16 |
| Flash Attention | `flash_attn`, `flash_attn_grad` | FP32, FP16, BF16 |

**Sources:** [paddle/phi/backends/xpu/xpu3_op_list.cc:22-2000]()

### XPU Kernel Implementation Pattern

XPU kernels follow a consistent implementation pattern using XDNN library functions:

```mermaid
graph TD
    KernelEntry["Kernel Entry Point<br/>e.g., ReluKernel"]
    
    AllocOutput["dev_ctx.template Alloc<T><br/>Allocate output tensor"]
    
    CheckEmpty{"out->numel() == 0?"}
    
    CallXDNN["Call XDNN function<br/>xpu::relu(ctx, x, out)"]
    
    ErrorCheck["PADDLE_ENFORCE_XDNN_SUCCESS<br/>Check return code"]
    
    Return["Return"]
    
    KernelEntry --> AllocOutput
    AllocOutput --> CheckEmpty
    CheckEmpty -->|Yes| Return
    CheckEmpty -->|No| CallXDNN
    CallXDNN --> ErrorCheck
    ErrorCheck --> Return
```

**Implementation Example: ReLU Activation on XPU**

The ReLU kernel for XPU demonstrates the typical structure:

1. Allocate output memory using `dev_ctx.template Alloc<T>(out)`
2. Early return if tensor is empty
3. Call XDNN library function with proper type casting
4. Check for errors with `PADDLE_ENFORCE_XDNN_SUCCESS`

**Sources:** [paddle/phi/kernels/xpu/activation_kernel.cc:86-97](), [paddle/phi/kernels/xpu/activation_grad_kernel.cc:23-42]()

### XPU Version Detection and Configuration

At runtime, PaddlePaddle detects and reports XPU library versions:

**Version Information Functions:**

```python
# Python API for querying XPU versions
paddle.version.xpu_xre()   # Returns XRE version (e.g., "5.7.0.0")
paddle.version.xpu_xccl()  # Returns XCCL version (e.g., "3.0.3.4")
paddle.version.xpu_xhpc()  # Returns XHPC version (e.g., "dev/20251106")
```

These versions are determined at build time and embedded into the Python package.

**Sources:** [python/setup.py.in:94-110](), [python/setup.py:393-414]()

---

## CPU Backend with OneDNN

The CPU backend leverages optimized libraries for performance on x86 and ARM architectures.

### CPU Optimization Libraries

| Library | Purpose | Enabled By |
|---------|---------|------------|
| OneDNN (MKL-DNN) | Deep learning primitives | `WITH_ONEDNN=ON` |
| Intel MKL | Math kernel library | `WITH_MKL=ON` |
| OpenBLAS | Alternative BLAS | `WITH_MKL=OFF` |

**OneDNN Integration:**

OneDNN provides optimized implementations of convolution, pooling, normalization, and other operations. PaddlePaddle can optionally use OneDNN for CPU execution.

**Configuration:**
- `ONEDNN_SHARED_LIB`: Path to libdnnl.so
- `WITH_ONEDNN`: Enable OneDNN support

**Sources:** [CMakeLists.txt:287-291](), [python/env_dict.py.in:52-54]()

---

## GPU Backend with CUDA

The GPU backend provides comprehensive support for NVIDIA GPUs through CUDA and associated libraries.

### CUDA Library Ecosystem

```mermaid
graph TB
    subgraph "CUDA Core"
        CUDARuntime["CUDA Runtime<br/>libcudart.so<br/>Device management, kernel launch"]
        NVRTC["NVRTC<br/>libnvrtc.so<br/>Runtime compilation"]
    end
    
    subgraph "Math Libraries"
        cuBLAS["cuBLAS<br/>libcublas.so<br/>Linear algebra"]
        cuDNN["cuDNN<br/>libcudnn.so<br/>Deep learning primitives"]
        cuRAND["cuRAND<br/>libcurand.so<br/>Random number generation"]
        cuSPARSE["cuSPARSE<br/>libcusparse.so<br/>Sparse operations"]
        cuSOLVER["cuSOLVER<br/>libcusolver.so<br/>Linear solvers"]
        cuFFT["cuFFT<br/>libcufft.so<br/>Fast Fourier Transform"]
    end
    
    subgraph "Communication"
        NCCL["NCCL<br/>libnccl.so<br/>Multi-GPU communication"]
    end
    
    subgraph "Inference"
        TensorRT["TensorRT<br/>libnvinfer.so<br/>Inference optimization"]
    end
    
    CUDARuntime -.used by.-> cuBLAS
    CUDARuntime -.used by.-> cuDNN
    CUDARuntime -.used by.-> cuRAND
    CUDARuntime -.used by.-> NCCL
    CUDARuntime -.used by.-> TensorRT
```

**CUDA Version Support:**

PaddlePaddle supports multiple CUDA versions with dynamic adaptation:
- CUDA 11.x series (11.8 commonly used)
- CUDA 12.x series (12.3, 12.4, 12.6)

**Dynamic Loading Example (cuBLAS):**

For CUDA 11: Searches for `cublas64_11.dll` (Windows) or `libcublas.so.11` (Linux)
For CUDA 12: Searches for `cublas64_12.dll` (Windows) or `libcublas.so.12` (Linux)

**Sources:** [paddle/phi/backends/dynload/dynamic_loader.cc:415-448](), [CMakeLists.txt:107-126]()

### GPU Context and Stream Management

The GPU backend manages CUDA streams for asynchronous execution:

```mermaid
graph LR
    GPUContext["phi::GPUContext"]
    
    StreamPool["Stream Pool"]
    DefaultStream["Default Stream<br/>stream()"]
    ComputeStream["Compute Streams<br/>Multi-stream execution"]
    
    EventMgmt["Event Management<br/>Synchronization"]
    
    cuBLASHandle["cuBLAS Handle<br/>Per-stream handles"]
    cuDNNHandle["cuDNN Handle<br/>Workspace management"]
    
    GPUContext --> StreamPool
    StreamPool --> DefaultStream
    StreamPool --> ComputeStream
    
    GPUContext --> EventMgmt
    GPUContext --> cuBLASHandle
    GPUContext --> cuDNNHandle
```

**Sources:** [paddle/phi/core/platform/device_context.cc]()

---

## ROCm Backend for AMD GPUs

The ROCm backend enables PaddlePaddle to run on AMD GPUs using the ROCm platform.

### ROCm Library Mapping

| CUDA Library | ROCm Equivalent | Purpose |
|--------------|-----------------|---------|
| CUDA Runtime | HIP Runtime | Device management |
| cuDNN | MIOpen | Deep learning primitives |
| cuBLAS | rocBLAS | Linear algebra |
| NCCL | RCCL | Multi-GPU communication |

**Build Configuration:**
- `WITH_ROCM=ON`: Enable ROCm support
- `ROCM_PATH`: Path to ROCm installation (default: `/opt/rocm`)

**Sources:** [CMakeLists.txt:62](), [paddle/phi/backends/dynload/dynamic_loader.cc:111-130]()

---

## Custom Device Plugin System

PaddlePaddle supports custom hardware devices through a plugin interface, allowing hardware vendors to integrate new accelerators.

### Custom Device Interface

```mermaid
graph TB
    CustomDevice["Custom Device Plugin"]
    
    DeviceImpl["Device Implementation<br/>InitDevice, DestroyDevice<br/>SetDevice, GetDevice"]
    
    StreamImpl["Stream Implementation<br/>CreateStream, DestroyStream<br/>Synchronize"]
    
    MemoryImpl["Memory Implementation<br/>Allocate, Deallocate<br/>MemoryCopy"]
    
    EventImpl["Event Implementation<br/>CreateEvent, RecordEvent<br/>SynchronizeEvent"]
    
    KernelImpl["Kernel Implementation<br/>Register custom kernels"]
    
    CustomDevice --> DeviceImpl
    CustomDevice --> StreamImpl
    CustomDevice --> MemoryImpl
    CustomDevice --> EventImpl
    CustomDevice --> KernelImpl
```

**Key Classes:**
- `phi::CustomContext`: Context for custom device execution
- `CustomDevice` plugin interface: Defines required callbacks for device integration

**Sources:** [paddle/phi/core/platform/device_context.cc](), [CMakeLists.txt:55-66]()

---

## Version and Dependency Tracking

PaddlePaddle tracks hardware backend versions for debugging and compatibility:

### Version Information API

```mermaid
graph LR
    VersionAPI["paddle.version module"]
    
    CUDA["cuda()<br/>Returns CUDA version"]
    cuDNN["cudnn()<br/>Returns cuDNN version"]
    NCCL["nccl()<br/>Returns NCCL version"]
    
    XPUXRE["xpu_xre()<br/>Returns XPU XRE version"]
    XPUXCCL["xpu_xccl()<br/>Returns XPU XCCL version"]
    XPUXHPC["xpu_xhpc()<br/>Returns XPU XHPC version"]
    
    ROCm["hip()<br/>Returns ROCm/HIP version"]
    
    TensorRT["tensorrt()<br/>Returns TensorRT version"]
    
    VersionAPI --> CUDA
    VersionAPI --> cuDNN
    VersionAPI --> NCCL
    VersionAPI --> XPUXRE
    VersionAPI --> XPUXCCL
    VersionAPI --> XPUXHPC
    VersionAPI --> ROCm
    VersionAPI --> TensorRT
```

**Version Detection:**

At build time, CMake determines library versions and embeds them into `env_dict.py`. At runtime, Python code reads these values and provides the `paddle.version` API.

**Example Usage:**
```python
import paddle

# Check backend support
print(f"CUDA: {paddle.version.cuda()}")      # e.g., "12.3"
print(f"cuDNN: {paddle.version.cudnn()}")    # e.g., "9.1.1"
print(f"XPU XRE: {paddle.version.xpu_xre()}") # e.g., "5.7.0.0"

# Show all version info
paddle.version.show()
```

**Sources:** [python/setup.py:347-414](), [python/setup.py.in:68-111](), [python/env_dict.py.in:1-131]()

---

## Backend Selection and Device Placement

Users control which backend executes operations through device selection APIs.

### Device Selection API

```python
import paddle

# Set default device
paddle.set_device('cpu')         # Use CPU
paddle.set_device('gpu:0')       # Use GPU 0
paddle.set_device('xpu:0')       # Use XPU 0
paddle.set_device('custom:0')    # Use custom device 0

# Query available devices
paddle.device.get_available_device()  # List all available devices
paddle.device.cuda.device_count()     # Number of CUDA GPUs
```

### Kernel Dispatch Logic

When an operation executes, PaddlePaddle selects the appropriate kernel based on:

1. **Backend**: Where the input tensors reside (CPU, GPU, XPU, etc.)
2. **Data Type**: Element type of tensors (float32, float16, etc.)
3. **Layout**: Memory layout (NCHW, NHWC, etc.)

```mermaid
graph TD
    Operation["User calls operation<br/>e.g., paddle.nn.functional.relu(x)"]
    
    GetInputs["Examine input tensors<br/>Extract place and dtype"]
    
    BuildKey["Construct KernelKey<br/>(backend, dtype, layout)"]
    
    QueryFactory["KernelFactory::Instance()<br/>.SelectKernel(key)"]
    
    CheckKernel{"Kernel exists?"}
    
    Execute["Execute kernel<br/>with DeviceContext"]
    
    Fallback["Try fallback strategies<br/>or throw error"]
    
    Operation --> GetInputs
    GetInputs --> BuildKey
    BuildKey --> QueryFactory
    QueryFactory --> CheckKernel
    CheckKernel -->|Yes| Execute
    CheckKernel -->|No| Fallback
```

**Sources:** [paddle/phi/core/kernel_factory.cc]()

---

## Summary

PaddlePaddle's hardware backend system provides:

1. **Unified Abstraction**: Single API across CPU, GPU, XPU, and custom devices
2. **Dynamic Loading**: Runtime discovery and loading of hardware libraries
3. **Flexible Configuration**: CMake-based build system adapts to available hardware
4. **Backend-Specific Optimizations**: Leverages vendor libraries (cuDNN, OneDNN, XDNN)
5. **Extensibility**: Plugin interface for custom hardware integration
6. **Version Tracking**: Runtime queries for library versions and capabilities

The system balances portability with performance by providing a common interface while allowing backend-specific implementations to fully utilize hardware capabilities.

---

