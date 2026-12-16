<!-- source: DeepWiki mcp.deepwiki.com · repo MegEngine/MegEngine · page 1 MegEngine Overview · fetched 2026-11-17 -->

# MegEngine Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/gflags.cmake](cmake/gflags.cmake)
- [dnn/src/CMakeLists.txt](dnn/src/CMakeLists.txt)
- [dnn/test/CMakeLists.txt](dnn/test/CMakeLists.txt)
- [imperative/CMakeLists.txt](imperative/CMakeLists.txt)
- [imperative/python/megengine/__init__.py](imperative/python/megengine/__init__.py)
- [imperative/python/megengine/core/tensor/array_method.py](imperative/python/megengine/core/tensor/array_method.py)
- [imperative/python/megengine/core/tensor/megbrain_graph.py](imperative/python/megengine/core/tensor/megbrain_graph.py)
- [imperative/python/megengine/core/tensor/utils.py](imperative/python/megengine/core/tensor/utils.py)
- [imperative/python/megengine/device.py](imperative/python/megengine/device.py)
- [imperative/python/megengine/functional/elemwise.py](imperative/python/megengine/functional/elemwise.py)
- [imperative/python/megengine/functional/math.py](imperative/python/megengine/functional/math.py)
- [imperative/python/megengine/functional/nn.py](imperative/python/megengine/functional/nn.py)
- [imperative/python/megengine/functional/tensor.py](imperative/python/megengine/functional/tensor.py)
- [imperative/python/megengine/functional/vision.py](imperative/python/megengine/functional/vision.py)
- [imperative/python/megengine/jit/__init__.py](imperative/python/megengine/jit/__init__.py)
- [imperative/python/megengine/jit/tracing.py](imperative/python/megengine/jit/tracing.py)
- [imperative/python/megengine/module/conv.py](imperative/python/megengine/module/conv.py)
- [imperative/python/megengine/tensor.py](imperative/python/megengine/tensor.py)
- [imperative/python/megengine/traced_module/serialization.py](imperative/python/megengine/traced_module/serialization.py)
- [imperative/python/megengine/utils/comp_graph_tools.py](imperative/python/megengine/utils/comp_graph_tools.py)
- [imperative/python/src/common.cpp](imperative/python/src/common.cpp)
- [imperative/python/src/graph_rt.cpp](imperative/python/src/graph_rt.cpp)
- [imperative/python/src/graph_rt.h](imperative/python/src/graph_rt.h)
- [imperative/python/src/tensor.cpp](imperative/python/src/tensor.cpp)
- [imperative/python/src/tensor.h](imperative/python/src/tensor.h)
- [imperative/python/src/tensor_utils.cpp](imperative/python/src/tensor_utils.cpp)
- [imperative/python/src/tensor_utils.h](imperative/python/src/tensor_utils.h)
- [imperative/python/test/conftest.py](imperative/python/test/conftest.py)
- [imperative/python/test/helpers/utils.py](imperative/python/test/helpers/utils.py)
- [imperative/python/test/unit/core/test_indexing_op.py](imperative/python/test/unit/core/test_indexing_op.py)
- [imperative/python/test/unit/core/test_megbrain_graph.py](imperative/python/test/unit/core/test_megbrain_graph.py)
- [imperative/python/test/unit/core/test_serialization.py](imperative/python/test/unit/core/test_serialization.py)
- [imperative/python/test/unit/core/test_tensor_wrapper.py](imperative/python/test/unit/core/test_tensor_wrapper.py)
- [imperative/python/test/unit/functional/test_elemwise.py](imperative/python/test/unit/functional/test_elemwise.py)
- [imperative/python/test/unit/functional/test_functional.py](imperative/python/test/unit/functional/test_functional.py)
- [imperative/python/test/unit/functional/test_tensor.py](imperative/python/test/unit/functional/test_tensor.py)
- [imperative/python/test/unit/jit/test_tracing.py](imperative/python/test/unit/jit/test_tracing.py)
- [imperative/python/test/unit/module/test_activation.py](imperative/python/test/unit/module/test_activation.py)
- [imperative/python/test/unit/module/test_conv.py](imperative/python/test/unit/module/test_conv.py)
- [imperative/src/impl/ops/concatenate.cpp](imperative/src/impl/ops/concatenate.cpp)
- [imperative/src/impl/ops/subtensor.cpp](imperative/src/impl/ops/subtensor.cpp)
- [imperative/test/CMakeLists.txt](imperative/test/CMakeLists.txt)
- [lite/CMakeLists.txt](lite/CMakeLists.txt)
- [lite/example/c_example/CMakeLists.txt](lite/example/c_example/CMakeLists.txt)
- [lite/example/cpp_example/CMakeLists.txt](lite/example/cpp_example/CMakeLists.txt)
- [lite/load_and_run/CMakeLists.txt](lite/load_and_run/CMakeLists.txt)
- [lite/test/CMakeLists.txt](lite/test/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/cambricon/include/megbrain/cambricon/cambricon_runtime_opr.h](src/cambricon/include/megbrain/cambricon/cambricon_runtime_opr.h)
- [src/core/impl/comp_node/atlas/comp_node.h](src/core/impl/comp_node/atlas/comp_node.h)
- [src/core/impl/comp_node/cambricon/comp_node.cpp](src/core/impl/comp_node/cambricon/comp_node.cpp)
- [src/core/impl/comp_node/cambricon/comp_node.h](src/core/impl/comp_node/cambricon/comp_node.h)
- [src/core/impl/comp_node/comp_node.cpp](src/core/impl/comp_node/comp_node.cpp)
- [src/core/impl/comp_node/cpu/comp_node.cpp](src/core/impl/comp_node/cpu/comp_node.cpp)
- [src/core/impl/comp_node/cpu/comp_node.h](src/core/impl/comp_node/cpu/comp_node.h)
- [src/core/impl/comp_node/cuda/comp_node.cpp](src/core/impl/comp_node/cuda/comp_node.cpp)
- [src/core/impl/comp_node/cuda/comp_node.h](src/core/impl/comp_node/cuda/comp_node.h)
- [src/core/impl/comp_node/mem_alloc/impl.cpp](src/core/impl/comp_node/mem_alloc/impl.cpp)
- [src/core/impl/comp_node/mem_alloc/impl.h](src/core/impl/comp_node/mem_alloc/impl.h)
- [src/core/impl/comp_node/rocm/comp_node.h](src/core/impl/comp_node/rocm/comp_node.h)
- [src/core/impl/comp_node_env.cpp](src/core/impl/comp_node_env.cpp)
- [src/core/impl/exception.cpp](src/core/impl/exception.cpp)
- [src/core/impl/tensor.cpp](src/core/impl/tensor.cpp)
- [src/core/include/megbrain/comp_node.h](src/core/include/megbrain/comp_node.h)
- [src/core/include/megbrain/comp_node/alloc.h](src/core/include/megbrain/comp_node/alloc.h)
- [src/core/include/megbrain/comp_node_env.h](src/core/include/megbrain/comp_node_env.h)
- [src/core/include/megbrain/exception.h](src/core/include/megbrain/exception.h)
- [src/core/test/comp_node.cpp](src/core/test/comp_node.cpp)
- [src/core/test/comp_node_helper.cpp](src/core/test/comp_node_helper.cpp)
- [src/core/test/graph/multi_thread.cpp](src/core/test/graph/multi_thread.cpp)
- [src/core/test/mem_alloc.cpp](src/core/test/mem_alloc.cpp)
- [src/megbrain_build_config.h.in](src/megbrain_build_config.h.in)
- [src/opr/impl/dnn/batch_norm.cpp](src/opr/impl/dnn/batch_norm.cpp)
- [src/opr/include/megbrain/opr/dnn/batch_norm.h](src/opr/include/megbrain/opr/dnn/batch_norm.h)
- [src/plugin/test/opr_io_dump.cpp](src/plugin/test/opr_io_dump.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



MegEngine is a deep learning framework that offers fast, scalable, and easy-to-use tensor computation capabilities. It provides a comprehensive set of tools for building, training, and deploying neural networks across various hardware platforms.

## Core Architecture

MegEngine adopts a layered architecture that consists of a Python frontend for user interaction and a high-performance C++ backend for computation. The system is designed to provide both flexibility for researchers and performance for production deployments.

```mermaid
flowchart TB
    subgraph "Python Frontend"
        PyAPI["Python API Layer"]
        Functional["Functional API"]
        Module["Module API"]
        AutoDiff["Autodiff & Gradient"]
        JIT["JIT Tracing"]
        TracedModule["Traced Module"]
    end
    
    subgraph "Imperative Runtime"
        Tensor["Tensor System"]
        Interpreter["Interpreter"]
        OpDef["Operation Definitions"]
    end
    
    subgraph "Graph Execution Engine"
        CompGraph["Computing Graph"]
        GOpt["Graph Optimization"]
        VarNodeMem["Memory Management"]
    end
    
    subgraph "Device Abstraction"
        CompNode["CompNode"]
        MemAlloc["Memory Allocator"]
    end
    
    subgraph "Backends"
        MegDNN["MegDNN Library"]
        CUDA["CUDA Backend"]
        CPU["CPU Backend"]
        Other["Other Backends"]
    end
    
    PyAPI --> Functional
    PyAPI --> Module
    PyAPI --> AutoDiff
    PyAPI --> JIT
    PyAPI --> TracedModule
    
    Functional --> Tensor
    Module --> Functional
    AutoDiff --> Tensor
    JIT --> Tensor
    TracedModule --> Module
    
    Tensor --> Interpreter
    Interpreter --> OpDef
    OpDef --> CompGraph
    
    CompGraph --> GOpt
    CompGraph --> VarNodeMem
    GOpt --> MegDNN
    
    Tensor --> CompNode
    CompGraph --> CompNode
    CompNode --> MemAlloc
    
    CompNode --> MegDNN
    MegDNN --> CUDA
    MegDNN --> CPU
    MegDNN --> Other
```

Sources:
- [imperative/python/src/tensor.cpp:60-120]()
- [imperative/python/megengine/tensor.py:22-71]()
- [imperative/python/megengine/jit/tracing.py:96-150]()
- [src/core/include/megbrain/comp_node.h:1-30]()
- [imperative/python/megengine/core/tensor/megbrain_graph.py:32-60]()

## Tensor System

The tensor system is the foundation of MegEngine, providing the primary data structure for representing multidimensional arrays of homogeneous data.

```mermaid
classDiagram
    class Tensor {
        +shape: tuple
        +dtype: numpy.dtype
        +device: string
        +format: string
        +numpy(): numpy.ndarray
        +astype(dtype): Tensor
        +reshape(shape): Tensor
        +to(device): Tensor
    }
    
    class _Tensor {
        -_impl: ValueRef
        +shape(): tuple
        +dtype(): numpy.dtype
        +device(): CompNode
        +format(): Format
    }
    
    class ArrayMethodMixin {
        +reshape()
        +transpose()
        +sum()
        +max()
        +min()
        +mean()
    }
    
    class TensorWrapper {
        -m_tensor: shared_ptr<Value>
        +numpy(): HostTensorND
        +shape(): ValueShape
        +dtype(): DType
        +device(): CompNode
    }
    
    Tensor --|> _Tensor
    Tensor --|> ArrayMethodMixin
    _Tensor ..> TensorWrapper
```

MegEngine's tensor system consists of:

1. **Python Tensor Class**: A high-level Python class providing a user-friendly interface
2. **C++ Core Implementation**: The underlying implementation that handles memory management, operations, and device communication
3. **Array Methods**: Methods for common tensor operations like reshaping, transposing, and reduction operations

Tensors can reside on different computing devices (CPU, GPU) and support various data types similar to NumPy arrays.

Sources:
- [imperative/python/megengine/tensor.py:22-71]()
- [imperative/python/src/tensor.cpp:64-160]()
- [imperative/python/megengine/core/tensor/array_method.py:1-30]()

## Operation System

MegEngine provides a rich set of operations that can be applied to tensors, organized into several functional modules:

### Functional API

The functional API is organized into multiple categories:

```mermaid
flowchart TB
    subgraph "MegEngine Functional API"
        Tensor["Tensor Operations\n(create, reshape, etc.)"]
        NN["Neural Network Operations\n(conv, pool, etc.)"]
        Elemwise["Elementwise Operations\n(add, mul, etc.)"]
        Math["Math Operations\n(sum, mean, etc.)"]
        Vision["Vision Operations\n(warp, resize, etc.)"]
    end
    
    F["F (functional)"] --> Tensor
    F --> NN
    F --> Elemwise
    F --> Math
    F --> Vision
    
    Tensor --> |"zeros, ones, eye"| Creation["Creation"]
    Tensor --> |"reshape, transpose"| Manipulation["Manipulation"]
    NN --> |"conv2d, linear"| Conv["Convolution"]
    NN --> |"batch_norm, layer_norm"| Norm["Normalization"]
    NN --> |"relu, sigmoid"| Activation["Activation"]
    NN --> |"max_pool2d, avg_pool2d"| Pooling["Pooling"]
    Elemwise --> |"add, sub, mul"| Arithmetic["Arithmetic"]
    Elemwise --> |"eq, gt, lt"| Comparison["Comparison"]
    Elemwise --> |"sin, cos, exp"| Transcendental["Transcendental"]
    Math --> |"sum, mean, max"| Reduction["Reduction"]
    Math --> |"norm, matmul"| LinearAlgebra["Linear Algebra"]
    Vision --> |"warp_affine, resize"| ImageTransform["Image Transform"]
```

The functional API provides various operations categorized by their functionality:

1. **Tensor Operations**: Creation, reshaping, and manipulation of tensors
2. **Neural Network Operations**: Operations commonly used in neural networks like convolution, pooling, and normalization
3. **Elementwise Operations**: Operations applied elementwise to tensors like arithmetic, comparison, and transcendental functions
4. **Math Operations**: Mathematical operations like reduction, linear algebra, and statistical functions
5. **Vision Operations**: Operations for computer vision tasks like image transformation and feature extraction

Sources:
- [imperative/python/megengine/functional/tensor.py:1-65]()
- [imperative/python/megengine/functional/nn.py:1-110]()
- [imperative/python/megengine/functional/elemwise.py:1-65]()
- [imperative/python/megengine/functional/math.py:1-50]()
- [imperative/python/megengine/functional/vision.py:1-35]()

## Execution Flow

MegEngine supports both imperative (eager) execution and graph execution modes:

```mermaid
flowchart TB
    subgraph "User Code"
        PythonCode["Python Code"]
    end
    
    subgraph "Execution Modes"
        ImperativeExec["Imperative Execution"]
        GraphExec["Graph Execution\n(via JIT Tracing)"]
    end
    
    subgraph "Core Runtime"
        Interpreter["Interpreter"]
        OpDef["Operation Definitions"]
        PhysTensor["Physical Tensors"]
    end
    
    subgraph "Backend Execution"
        CompNode["CompNode"]
        MegDNN["MegDNN"]
        DeviceKernels["Device-Specific Kernels"]
    end
    
    PythonCode --> ImperativeExec
    PythonCode --> GraphExec
    
    ImperativeExec --> Interpreter
    GraphExec --> Interpreter
    
    Interpreter --> OpDef
    OpDef --> PhysTensor
    
    PhysTensor --> CompNode
    CompNode --> MegDNN
    MegDNN --> DeviceKernels
    
    ImperativeExec --> |"Dynamic Shape"| RuntimeShape["Runtime Shape Inference"]
    GraphExec --> |"Static Shape"| StaticShape["Static Shape Analysis"]
```

MegEngine supports two primary execution modes:

1. **Imperative Execution**: Operations are executed immediately as they are called (similar to PyTorch's eager mode)
2. **Graph Execution**: Operations are traced to build a computational graph that can be optimized and executed later (via JIT tracing)

The execution flow involves:

1. **Python API**: User code calls Python API functions
2. **Interpreter**: The core interpreter processes the operations
3. **Physical Tensors**: Operations create and manipulate physical tensors
4. **CompNode**: Execution is dispatched to the appropriate computing device
5. **Device Kernels**: Device-specific kernels perform the actual computation

Sources:
- [imperative/python/megengine/jit/tracing.py:96-150]()
- [imperative/python/src/tensor.cpp:82-160]()
- [imperative/python/megengine/core/tensor/megbrain_graph.py:32-86]()

## Device Abstraction

MegEngine abstracts hardware devices through the CompNode system, which provides a unified interface for operations on different computing devices:

```mermaid
flowchart TB
    subgraph "Device Abstraction"
        CompNode["CompNode"]
        CompNodeEnv["CompNode Environment"]
    end
    
    subgraph "Backend Implementations"
        CPUImpl["CPU Implementation"]
        CUDAImpl["CUDA Implementation"]
        CambriconImpl["Cambricon Implementation"]
        OtherImpl["Other Implementations"]
    end
    
    subgraph "Memory Management"
        DevMemAlloc["Device Memory Allocator"]
        HostMemAlloc["Host Memory Allocator"]
        MemCache["Memory Cache"]
    end
    
    CompNode --> CompNodeEnv
    CompNodeEnv --> CPUImpl
    CompNodeEnv --> CUDAImpl
    CompNodeEnv --> CambriconImpl
    CompNodeEnv --> OtherImpl
    
    CPUImpl --> HostMemAlloc
    CUDAImpl --> DevMemAlloc
    CambriconImpl --> DevMemAlloc
    
    DevMemAlloc --> MemCache
    HostMemAlloc --> MemCache
```

The device abstraction system consists of:

1. **CompNode**: The central abstraction representing a computing device (CPU, GPU, etc.)
2. **CompNode Environment**: Environment-specific implementation for different device types
3. **Memory Management**: Device-specific memory allocation and management
4. **Multiple Backends**: Support for various hardware backends including CPU, CUDA (for NVIDIA GPUs), and others like Cambricon

CompNode provides a unified interface for:
- Allocating and managing device memory
- Synchronizing execution across devices
- Copying data between devices
- Executing operations on specific devices

Sources:
- [src/core/include/megbrain/comp_node.h:1-30]()
- [src/core/include/megbrain/comp_node_env.h:1-20]()
- [src/core/impl/comp_node/cpu/comp_node.cpp:1-15]()
- [src/core/impl/comp_node/cambricon/comp_node.cpp:1-5]()
- [imperative/python/megengine/device.py:1-20]()

## JIT and Tracing

MegEngine provides Just-In-Time (JIT) compilation and tracing capabilities for optimizing execution:

```mermaid
flowchart TB
    subgraph "JIT System"
        Trace["trace Class"]
        TraceExecution["Traced Execution"]
        SymbolicExecution["Symbolic Execution"]
    end
    
    subgraph "Graph Optimization"
        GraphOpt["Graph Optimization"]
        DTRConfig["Dynamic Tensor Rematerialization"]
        SublinearMemory["Sublinear Memory Config"]
    end
    
    subgraph "Compiled Execution"
        CompiledGraph["Compiled Graph"]
        ExecutionEngine["Execution Engine"]
    end
    
    UserFunction["User-defined Function"] --> Trace
    Trace --> TraceExecution
    Trace --> SymbolicExecution
    
    TraceExecution --> GraphOpt
    SymbolicExecution --> GraphOpt
    
    GraphOpt --> DTRConfig
    GraphOpt --> SublinearMemory
    
    GraphOpt --> CompiledGraph
    CompiledGraph --> ExecutionEngine
    
    ExecutionEngine --> OptimizedExecution["Optimized Execution"]
```

The JIT and tracing system enables:

1. **Tracing User Functions**: Recording operations performed by user-defined functions
2. **Graph Optimization**: Analyzing and optimizing the recorded operations
3. **Memory Optimization**: Optimizing memory usage during execution
4. **Compiled Execution**: Executing the optimized graph for better performance

This system is particularly useful for:
- Accelerating the execution of neural networks
- Reducing memory consumption during training and inference
- Enabling deployment on resource-constrained devices
- Supporting hardware-specific optimizations

Sources:
- [imperative/python/megengine/jit/tracing.py:96-225]()
- [imperative/python/src/graph_rt.cpp:1-50]()

## Build System and Configuration

MegEngine uses CMake as its build system and provides extensive configuration options:

| Category | Options | Description |
|----------|---------|-------------|
| Core Features | `MGE_WITH_JIT` | Enable JIT compilation support |
| | `MGE_WITH_DISTRIBUTED` | Enable distributed training support |
| | `MGE_INFERENCE_ONLY` | Build inference-only library |
| Hardware Support | `MGE_WITH_CUDA` | Enable CUDA support |
| | `MGE_WITH_CAMBRICON` | Enable Cambricon support |
| | `MGE_WITH_ATLAS` | Enable Atlas support |
| | `MGE_WITH_ROCM` | Enable ROCm support |
| Optimization | `MGE_WITH_HALIDE` | Enable Halide JIT |
| | `MGE_WITH_JIT_MLIR` | Enable MLIR JIT |
| | `MGE_WITH_MIDOUT_PROFILE` | Enable profiling |

The build system allows customization for different deployment scenarios:
- Desktop development
- Server deployment
- Mobile and embedded deployment
- Cloud and distributed training

Sources:
- [CMakeLists.txt:63-102]()
- [src/CMakeLists.txt:1-20]()

## Summary

MegEngine is a comprehensive deep learning framework that provides:

1. **Tensor Computation**: A powerful tensor system with support for various operations
2. **Neural Network Building Blocks**: Common neural network layers and modules
3. **Multi-device Support**: Unified interface for CPU, GPU, and other hardware accelerators
4. **Optimization Capabilities**: Graph optimization for training and inference
5. **JIT and Tracing**: Tools for accelerating execution
6. **Deployment Options**: Support for different deployment scenarios from research to production

Its layered architecture allows both flexibility for researchers and performance for production, making it suitable for a wide range of deep learning applications.

Sources:
- [imperative/python/megengine/__init__.py:1-70]()
- [CMakeLists.txt:1-60]()

---

