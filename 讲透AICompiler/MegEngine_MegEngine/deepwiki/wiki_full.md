# Page: MegEngine Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/__init__.py](imperative/python/megengine/__init__.py)
- [imperative/python/megengine/core/tensor/megbrain_graph.py](imperative/python/megengine/core/tensor/megbrain_graph.py)
- [imperative/python/megengine/device.py](imperative/python/megengine/device.py)
- [imperative/python/megengine/dtr/dtr.py](imperative/python/megengine/dtr/dtr.py)
- [imperative/python/megengine/jit/__init__.py](imperative/python/megengine/jit/__init__.py)
- [imperative/python/megengine/jit/tracing.py](imperative/python/megengine/jit/tracing.py)
- [imperative/python/megengine/tensor.py](imperative/python/megengine/tensor.py)
- [imperative/python/megengine/traced_module/serialization.py](imperative/python/megengine/traced_module/serialization.py)
- [imperative/python/megengine/utils/comp_graph_tools.py](imperative/python/megengine/utils/comp_graph_tools.py)
- [imperative/python/megengine/utils/profiler.py](imperative/python/megengine/utils/profiler.py)
- [imperative/python/src/common.cpp](imperative/python/src/common.cpp)
- [imperative/python/src/graph_rt.cpp](imperative/python/src/graph_rt.cpp)
- [imperative/python/src/graph_rt.h](imperative/python/src/graph_rt.h)
- [imperative/python/src/tensor.cpp](imperative/python/src/tensor.cpp)
- [imperative/python/src/tensor.h](imperative/python/src/tensor.h)
- [imperative/python/test/conftest.py](imperative/python/test/conftest.py)
- [imperative/python/test/integration/test_dtr.py](imperative/python/test/integration/test_dtr.py)
- [imperative/python/test/integration/test_grad_detach.py](imperative/python/test/integration/test_grad_detach.py)
- [imperative/python/test/unit/core/test_interpreter.py](imperative/python/test/unit/core/test_interpreter.py)
- [imperative/python/test/unit/core/test_megbrain_graph.py](imperative/python/test/unit/core/test_megbrain_graph.py)
- [imperative/python/test/unit/core/test_serialization.py](imperative/python/test/unit/core/test_serialization.py)
- [imperative/python/test/unit/core/test_tensor_wrapper.py](imperative/python/test/unit/core/test_tensor_wrapper.py)
- [imperative/python/test/unit/jit/test_tracing.py](imperative/python/test/unit/jit/test_tracing.py)
- [imperative/src/impl/interpreter/commands.h](imperative/src/impl/interpreter/commands.h)
- [imperative/src/impl/interpreter/interpreter_impl.cpp](imperative/src/impl/interpreter/interpreter_impl.cpp)
- [imperative/src/impl/interpreter/interpreter_impl.h](imperative/src/impl/interpreter/interpreter_impl.h)
- [imperative/src/impl/interpreter/option_manager.h](imperative/src/impl/interpreter/option_manager.h)
- [imperative/src/impl/interpreter/tensor_info.h](imperative/src/impl/interpreter/tensor_info.h)
- [imperative/src/impl/profiler.cpp](imperative/src/impl/profiler.cpp)
- [imperative/src/impl/profiler/chrome_timeline.cpp](imperative/src/impl/profiler/chrome_timeline.cpp)
- [imperative/src/impl/profiler/events.h](imperative/src/impl/profiler/events.h)
- [imperative/src/impl/profiler/formats.h](imperative/src/impl/profiler/formats.h)
- [imperative/src/impl/profiler/memory_chunk.cpp](imperative/src/impl/profiler/memory_chunk.cpp)
- [imperative/src/impl/profiler/states.h](imperative/src/impl/profiler/states.h)
- [imperative/src/include/megbrain/imperative/interpreter.h](imperative/src/include/megbrain/imperative/interpreter.h)
- [imperative/src/include/megbrain/imperative/profiler.h](imperative/src/include/megbrain/imperative/profiler.h)
- [imperative/src/include/megbrain/imperative/utils/to_string.h](imperative/src/include/megbrain/imperative/utils/to_string.h)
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
- [src/core/impl/graph/bases.cpp](src/core/impl/graph/bases.cpp)
- [src/core/impl/graph/cg_impl.cpp](src/core/impl/graph/cg_impl.cpp)
- [src/core/impl/graph/cg_impl.h](src/core/impl/graph/cg_impl.h)
- [src/core/impl/graph/eager_eval.cpp](src/core/impl/graph/eager_eval.cpp)
- [src/core/impl/graph/grad_manager.cpp](src/core/impl/graph/grad_manager.cpp)
- [src/core/impl/graph/operator_node.cpp](src/core/impl/graph/operator_node.cpp)
- [src/core/impl/graph/seq_comp_node_opt_impl.cpp](src/core/impl/graph/seq_comp_node_opt_impl.cpp)
- [src/core/impl/graph/seq_comp_node_opt_impl.h](src/core/impl/graph/seq_comp_node_opt_impl.h)
- [src/core/impl/graph/static_infer_impl.cpp](src/core/impl/graph/static_infer_impl.cpp)
- [src/core/impl/graph/static_infer_impl.h](src/core/impl/graph/static_infer_impl.h)
- [src/core/impl/graph/symbol_var.cpp](src/core/impl/graph/symbol_var.cpp)
- [src/core/impl/graph/topo_sort.cpp](src/core/impl/graph/topo_sort.cpp)
- [src/core/impl/graph/var_node.cpp](src/core/impl/graph/var_node.cpp)
- [src/core/impl/graph/var_node_mem_mgr.cpp](src/core/impl/graph/var_node_mem_mgr.cpp)
- [src/core/impl/graph/var_node_mem_mgr.h](src/core/impl/graph/var_node_mem_mgr.h)
- [src/core/impl/graph/var_node_mem_mgr/defrag.cpp](src/core/impl/graph/var_node_mem_mgr/defrag.cpp)
- [src/core/impl/tensor.cpp](src/core/impl/tensor.cpp)
- [src/core/include/megbrain/comp_node.h](src/core/include/megbrain/comp_node.h)
- [src/core/include/megbrain/comp_node/alloc.h](src/core/include/megbrain/comp_node/alloc.h)
- [src/core/include/megbrain/comp_node_env.h](src/core/include/megbrain/comp_node_env.h)
- [src/core/include/megbrain/exception.h](src/core/include/megbrain/exception.h)
- [src/core/include/megbrain/graph/cg.h](src/core/include/megbrain/graph/cg.h)
- [src/core/include/megbrain/graph/operator_node.h](src/core/include/megbrain/graph/operator_node.h)
- [src/core/include/megbrain/graph/seq_comp_node_opt.h](src/core/include/megbrain/graph/seq_comp_node_opt.h)
- [src/core/include/megbrain/graph/var_node.h](src/core/include/megbrain/graph/var_node.h)
- [src/core/include/megbrain/utils/mempool.h](src/core/include/megbrain/utils/mempool.h)
- [src/core/test/comp_node.cpp](src/core/test/comp_node.cpp)
- [src/core/test/comp_node_helper.cpp](src/core/test/comp_node_helper.cpp)
- [src/core/test/graph/misc.cpp](src/core/test/graph/misc.cpp)
- [src/core/test/graph/multi_thread.cpp](src/core/test/graph/multi_thread.cpp)
- [src/core/test/mem_alloc.cpp](src/core/test/mem_alloc.cpp)
- [src/plugin/test/opr_io_dump.cpp](src/plugin/test/opr_io_dump.cpp)

</details>



This document provides a high-level overview of MegEngine's architecture, explaining how its major components interact to form a complete deep learning framework. It focuses on the core systems that enable tensor computation, device abstraction, execution strategies, and memory management.

## Core Architecture Components

MegEngine's architecture can be divided into several major subsystems that work together to provide a complete deep learning framework:

```mermaid
graph TD
    subgraph "User Interface Layer"
        PythonAPI["Python API\nimperative/python/megengine/"]
        TensorClass["Tensor\nimperative/python/megengine/tensor.py"]
        Functional["Functional API\nimperative/python/megengine/functional"]
        JIT["JIT & Tracing\nimperative/python/megengine/jit"]
    end

    subgraph "Core Runtime Layer"
        Interpreter["Interpreter\nimperative/src/impl/interpreter"]
        InterpreterChannel["Channel\nimperative/src/impl/interpreter/interpreter_impl.h"]
        OpDef["Operation Definition\nimperative/src/include/megbrain/imperative/op_def.h"]
        TransformationSystem["Transformation System\nimperative/src/impl/interpreter"]
    end

    subgraph "Execution Layer"
        ComputingGraph["Computing Graph\nsrc/core/include/megbrain/graph/cg.h"]
        AsyncExecutable["AsyncExecutable\nsrc/core/include/megbrain/graph/cg.h"]
        GraphOptimization["Graph Optimization\nsrc/gopt/"]
    end

    subgraph "Device Abstraction Layer"
        CompNode["CompNode\nsrc/core/include/megbrain/comp_node.h"]
        CPUImpl["CPU Implementation\nsrc/core/impl/comp_node/cpu/"]
        CUDAImpl["CUDA Implementation\nsrc/core/impl/comp_node/cuda/"]
        OtherImpls["Other Device Implementations\n(CAMBRICON, ATLAS, ROCM)"]
    end

    subgraph "Memory Management Layer"
        MemoryAllocator["Device Memory Allocator\nsrc/core/include/megbrain/graph/cg.h"]
        TensorStorage["Tensor Storage\nsrc/core/impl/tensor.cpp"]
        DTR["Dynamic Tensor Release\nimperative/src/impl/interpreter/interpreter_impl.h"]
    end

    %% Connections between components
    PythonAPI --> TensorClass
    PythonAPI --> Functional
    PythonAPI --> JIT

    TensorClass --> Interpreter
    Functional --> OpDef
    JIT --> ComputingGraph
    JIT --> Interpreter

    Interpreter --> InterpreterChannel
    Interpreter --> OpDef
    Interpreter --> TransformationSystem
    
    InterpreterChannel --> CompNode
    OpDef --> ComputingGraph
    
    ComputingGraph --> AsyncExecutable
    ComputingGraph --> GraphOptimization
    AsyncExecutable --> CompNode

    CompNode --> CPUImpl
    CompNode --> CUDAImpl
    CompNode --> OtherImpls

    CompNode --> MemoryAllocator
    MemoryAllocator --> TensorStorage
    Interpreter --> DTR
```

Sources: 
- [imperative/python/src/tensor.cpp](imperative/python/src/tensor.cpp)
- [imperative/python/megengine/tensor.py](imperative/python/megengine/tensor.py)
- [imperative/python/megengine/jit/tracing.py](imperative/python/megengine/jit/tracing.py)
- [src/core/include/megbrain/comp_node.h](src/core/include/megbrain/comp_node.h)
- [src/core/include/megbrain/graph/cg.h](src/core/include/megbrain/graph/cg.h)
- [imperative/src/impl/interpreter/interpreter_impl.cpp](imperative/src/impl/interpreter/interpreter_impl.cpp)

## Execution Models

MegEngine supports two primary execution models: imperative execution and graph-based execution. The execution flow for these models is illustrated below:

```mermaid
flowchart TD
    subgraph "Python Code"
        PyCode["User Python Code"]
        Tensor["MegEngine Tensor"]
        Operation["Tensor Operations"]
    end

    subgraph "Imperative Execution"
        Interpreter["Interpreter\nimperative/src/impl/interpreter/interpreter_impl.cpp"]
        Channel["Channel\nimperative/src/impl/interpreter/interpreter_impl.h"]
        OpDispatch["Operation Dispatch\ninterpreter::apply_op()"]
        WorkerQueue["Worker Queue\nChannelImpl::WorkQueue"]
    end

    subgraph "Graph-based Execution"
        Tracing["JIT Tracing\nimperative/python/megengine/jit/tracing.py"]
        CG["Computing Graph\nsrc/core/include/megbrain/graph/cg.h"]
        GraphOpt["Graph Optimization\nsrc/gopt/"]
        AsyncExec["AsyncExecutable\ncg::AsyncExecutable"]
    end

    subgraph "Common Backend"
        DeviceOps["Device Operations\nMegDNN Backend"]
        CompNodes["Computing Nodes\nsrc/core/impl/comp_node/"]
        MemAlloc["Memory Allocation"]
    end

    %% Flow for imperative execution
    PyCode --> Tensor
    Tensor --> Operation
    Operation --> |"Immediate Execution"| Interpreter
    Interpreter --> Channel
    Channel --> OpDispatch
    OpDispatch --> WorkerQueue
    WorkerQueue --> DeviceOps

    %% Flow for graph-based execution
    PyCode --> |"JIT Tracing"| Tracing
    Tracing --> CG
    CG --> GraphOpt
    GraphOpt --> AsyncExec
    AsyncExec --> DeviceOps

    %% Common backend
    DeviceOps --> CompNodes
    CompNodes --> MemAlloc
```

Sources:
- [imperative/python/megengine/jit/tracing.py](imperative/python/megengine/jit/tracing.py)
- [imperative/src/impl/interpreter/interpreter_impl.cpp](imperative/src/impl/interpreter/interpreter_impl.cpp)
- [imperative/src/impl/interpreter/interpreter_impl.h](imperative/src/impl/interpreter/interpreter_impl.h)
- [src/core/include/megbrain/graph/cg.h](src/core/include/megbrain/graph/cg.h)

## Tensor System

The Tensor system is the core data structure in MegEngine and serves as the primary interface for users.

### Tensor Architecture

```mermaid
classDiagram
    class PythonTensor {
        +numpy() ndarray
        +device str
        +dtype dtype
        +shape tuple
        +_reset(other)
    }

    class TensorWrapper {
        -m_tensor Tensor
        +numpy()
        +shape()
        +dtype()
        +device()
        +format()
    }

    class CPPTensor {
        -m_data ValueRef
        +dtype() DType
        +comp_node() CompNode
        +shape() ValueShape
        +format() Format
    }

    class ValueRef {
        +unwrap()
        +data()
        +watch()
    }

    class PhysicalTensor {
        +layout()
        +device()
        +raw_ptr()
    }

    PythonTensor --> TensorWrapper : "Python to C++ binding"
    TensorWrapper --> CPPTensor : "Contains"
    CPPTensor --> ValueRef : "References"
    ValueRef --> PhysicalTensor : "Points to"
```

The Tensor system bridges Python and C++:

1. **Python Tensor API**: The `Tensor` class ([imperative/python/megengine/tensor.py](imperative/python/megengine/tensor.py)) provides the user-facing interface.

2. **C++ Implementation**: The actual tensor data and operations are implemented in C++ with Python bindings:
   - `TensorWrapper` ([imperative/python/src/tensor.h](imperative/python/src/tensor.h)): Acts as the bridge between Python and C++
   - `Tensor` (C++ implementation): Manages the actual tensor data

3. **Value References**: Tensors are internally represented by `ValueRef` objects that point to the actual tensor data.

Sources:
- [imperative/python/src/tensor.cpp](imperative/python/src/tensor.cpp)
- [imperative/python/src/tensor.h](imperative/python/src/tensor.h)
- [imperative/python/megengine/tensor.py](imperative/python/megengine/tensor.py)

## Interpreter System

The Interpreter system is responsible for executing operations in the imperative execution model.

```mermaid
flowchart TD
    subgraph "Interpreter System"
        Interpreter["Interpreter\nSingleton Class"]
        Channel["Channel\nExecution Context"]
        TensorInfo["TensorInfo\nTensor Metadata"]
        WorkQueue["WorkQueue\nTask Queue"]
        Commands["Commands\nTask Types"]
    end

    subgraph "Command Types"
        ApplyOp["ApplyOp\nExecute Operations"]
        Put["Put\nAdd Tensor"]
        Del["Del\nDelete Tensor"]
        Drop["Drop\nDTR Command"]
    end

    subgraph "Memory Management"
        DTR["Dynamic Tensor Release\nMemory Optimization"]
        Pool["TensorInfo Pool"]
    end

    Interpreter --> |"creates"| Channel
    Channel --> |"contains"| WorkQueue
    Channel --> |"manages"| TensorInfo
    WorkQueue --> |"processes"| Commands
    
    Commands --> ApplyOp
    Commands --> Put
    Commands --> Del
    Commands --> Drop
    
    TensorInfo --> |"tracked by"| DTR
    Channel --> |"uses"| Pool
    DTR --> |"optimizes"| TensorInfo
```

Key components:

1. **Interpreter**: The main class that provides the interface for executing operations.

2. **Channel**: Represents an execution context. Each Python thread typically has one Channel.

3. **WorkQueue**: A task queue that processes commands asynchronously.

4. **TensorInfo**: Stores metadata about tensors, including their shape, device, and status.

5. **Dynamic Tensor Release (DTR)**: A memory optimization system that automatically releases tensors that are no longer needed.

Sources:
- [imperative/src/impl/interpreter/interpreter_impl.cpp](imperative/src/impl/interpreter/interpreter_impl.cpp)
- [imperative/src/impl/interpreter/interpreter_impl.h](imperative/src/impl/interpreter/interpreter_impl.h)
- [imperative/src/impl/interpreter/commands.h](imperative/src/impl/interpreter/commands.h)

## Device Abstraction Layer

MegEngine's device abstraction layer provides a unified interface for executing operations on different hardware devices.

```mermaid
classDiagram
    class CompNode {
        +DeviceType type
        +Locator locator
        +sync()
        +comp_node()
        +device_type()
    }

    class Locator {
        +DeviceType type
        +int device
        +int stream
        +to_string()
        +parse(string)
    }

    class DeviceType {
        <<enumeration>>
        UNSPEC
        CUDA
        CPU
        CAMBRICON
        ROCM
        ATLAS
        MULTITHREAD
    }

    class CompNodeImpl {
        <<interface>>
        +add_callback(Task)
        +sync()
        +device_type()
    }

    class CudaCompNode {
        -cudaStream_t stream
        +sync()
        +device_type()
    }

    class CpuCompNode {
        -std::thread worker
        +sync()
        +device_type()
    }

    class CambriconCompNode {
        +sync()
        +device_type()
    }

    class RocmCompNode {
        +sync()
        +device_type()
    }

    class AtlasCompNode {
        +sync()
        +device_type()
    }

    CompNode --> Locator : "Contains"
    CompNode --> CompNodeImpl : "Implements"
    Locator --> DeviceType : "Uses"
    
    CompNodeImpl <|-- CudaCompNode : "Implements"
    CompNodeImpl <|-- CpuCompNode : "Implements"
    CompNodeImpl <|-- CambriconCompNode : "Implements"
    CompNodeImpl <|-- RocmCompNode : "Implements"
    CompNodeImpl <|-- AtlasCompNode : "Implements"
```

Key components:

1. **CompNode**: The main interface for device abstraction. A CompNode represents a computing resource with its own execution stream.

2. **Locator**: Identifies a specific computing device and stream.

3. **DeviceType**: Enum representing the different types of hardware devices supported.

4. **CompNodeImpl**: The implementation interface for different device types.

5. **Device-Specific Implementations**: Each device type has its own implementation of the CompNodeImpl interface.

Sources:
- [src/core/include/megbrain/comp_node.h](src/core/include/megbrain/comp_node.h)
- [src/core/impl/comp_node/comp_node.cpp](src/core/impl/comp_node/comp_node.cpp)
- [src/core/impl/comp_node/cpu/comp_node.cpp](src/core/impl/comp_node/cpu/comp_node.cpp)
- [src/core/impl/comp_node/cuda/comp_node.cpp](src/core/impl/comp_node/cuda/comp_node.cpp)
- [src/core/impl/comp_node/cambricon/comp_node.cpp](src/core/impl/comp_node/cambricon/comp_node.cpp)

## Computing Graph System

For optimized execution, MegEngine uses a Computing Graph system that allows for static analysis and optimization.

```mermaid
flowchart TD
    subgraph "Computing Graph System"
        CG["ComputingGraph\nOwns the graph"]
        VarNode["VarNode\nTensor representation"]
        OpNode["OperatorNode\nOperation representation"]
        StaticInfer["Static Inference\nShape/value inference"]
    end

    subgraph "Graph Optimization"
        GraphOpt["Graph Optimization\nOptimizes the graph"]
        InferenceOpt["Optimize for Inference\nInference-specific optimizations"]
        AlgoChooser["Algorithm Chooser\nSelects best algorithm"]
    end

    subgraph "Execution"
        AsyncExec["AsyncExecutable\nExecutes the graph"]
        CompSeq["Computing Sequence\nExecution plan"]
        DevMem["Device Memory Management\nAllocates memory"]
    end

    CG --> VarNode
    CG --> OpNode
    VarNode --> |"input/output"| OpNode
    CG --> StaticInfer

    CG --> GraphOpt
    GraphOpt --> InferenceOpt
    GraphOpt --> AlgoChooser

    CG --> |"compile()"| AsyncExec
    AsyncExec --> CompSeq
    AsyncExec --> DevMem
```

Key components:

1. **ComputingGraph**: The main class that owns the graph and provides methods for building and compiling it.

2. **VarNode**: Represents a tensor within the graph.

3. **OperatorNode**: Represents an operation that takes input VarNodes and produces output VarNodes.

4. **Static Inference**: Performs shape and value inference for nodes in the graph.

5. **Graph Optimization**: Applies various optimizations to the graph before execution.

6. **AsyncExecutable**: Executes the optimized graph on the target devices.

Sources:
- [src/core/include/megbrain/graph/cg.h](src/core/include/megbrain/graph/cg.h)
- [src/core/impl/graph/cg_impl.cpp](src/core/impl/graph/cg_impl.cpp)
- [imperative/python/megengine/core/tensor/megbrain_graph.py](imperative/python/megengine/core/tensor/megbrain_graph.py)

## JIT Tracing System

The JIT (Just-In-Time) tracing system allows for capturing and optimizing execution traces.

```mermaid
flowchart TD
    subgraph "JIT Tracing"
        Trace["Trace\nC++ Trace Object"]
        TracePy["trace class\nPython Wrapper"]
        OpSeq["Operation Sequence\nRecorded Operations"]
        SymbolicExec["Symbolic Execution\nFor shape inference"]
    end

    subgraph "Integration"
        ExcludeFromTrace["exclude_from_trace\nExcludes code sections"]
        ActiveTrace["active_trace\nCurrent trace"]
        TraceExit["trace.exit()\nFinalize tracing"]
    end

    subgraph "Optimization"
        GraphOpt["Graph Optimization\nOptimizes captured trace"]
        DTRConfig["DTR Configuration\nMemory optimization"]
        SublinearConfig["Sublinear Memory Config\nMemory optimization"]
    end

    TracePy --> |"contains"| Trace
    TracePy --> |"records"| OpSeq
    Trace --> |"enables"| SymbolicExec

    TracePy --> |"sets"| ActiveTrace
    ExcludeFromTrace --> |"modifies"| ActiveTrace
    ActiveTrace --> |"calls"| TraceExit

    TracePy --> |"configures"| GraphOpt
    TracePy --> |"configures"| DTRConfig
    TracePy --> |"configures"| SublinearConfig
```

Key components:

1. **Trace**: The core class that captures and records operations.

2. **TracePy (trace class)**: The Python wrapper around the C++ Trace object.

3. **Operation Sequence**: The sequence of operations recorded during tracing.

4. **Symbolic Execution**: Used for shape inference during tracing.

5. **Active Trace**: A global variable that points to the current active trace.

6. **Optimization Configurations**: Various options for optimizing the traced graph.

Sources:
- [imperative/python/megengine/jit/tracing.py](imperative/python/megengine/jit/tracing.py)
- [imperative/python/src/graph_rt.cpp](imperative/python/src/graph_rt.cpp)

## Memory Management

MegEngine provides sophisticated memory management systems for both imperative and graph-based execution.

### Dynamic Tensor Release (DTR)

DTR is a memory optimization mechanism that automatically releases tensors that are no longer needed, reducing memory usage during execution.

```mermaid
flowchart TD
    subgraph "DTR System"
        DynamicSublinear["DynamicSublinear\nMemory Optimization"]
        Candidates["Candidates\nEvictable Tensors"]
        PinUnpin["Pin/Unpin\nProtect tensors in use"]
    end

    subgraph "Eviction Strategy"
        FindBest["find_best_tensor()\nFind tensor to evict"]
        EstimateCost["estimate_neighbor_cost()\nCost estimation"]
        UpdateDSU["update_dsu_after_evict()\nUpdate DSU data structure"]
    end

    subgraph "Integration"
        AutoEvict["auto_evict()\nAutomatic eviction"]
        AllocWithEvict["alloc_tensor_with_evict()\nAllocation with eviction"]
        EnableOption["enable_dtr_auto_drop\nEnable/disable DTR"]
    end

    DynamicSublinear --> |"manages"| Candidates
    DynamicSublinear --> |"implements"| PinUnpin

    DynamicSublinear --> |"calls"| FindBest
    FindBest --> |"calls"| EstimateCost
    FindBest --> |"calls"| UpdateDSU

    DynamicSublinear --> |"provides"| AutoEvict
    AutoEvict --> |"called by"| AllocWithEvict
    EnableOption --> |"controls"| AutoEvict
```

### Memory Allocators

MegEngine employs a hierarchy of memory allocators for different devices and scenarios.

```mermaid
classDiagram
    class DeviceMemoryAllocator {
        <<interface>>
        +alloc_static(graph, dest, size)
        +alloc_dynamic(var, dest, size)
        +defrag_prealloc_contig(graph, comp_node, size)
        +static_alloc_version(graph)
    }

    class RawAllocator {
        <<interface>>
        +alloc(size)
        +free(ptr)
        +get_mem_info(free, tot)
    }

    class CudaRawAllocator {
        +alloc(size)
        +free(ptr)
        +get_mem_info(free, tot)
    }

    class CpuRawAllocator {
        +alloc(size)
        +free(ptr)
        +get_mem_info(free, tot)
    }

    class CambriconRawAllocator {
        +alloc(size)
        +free(ptr)
        +get_mem_info(free, tot)
    }

    class FwdDevMemAlloc {
        -m_raw_allocator
        +alloc(size)
        +free(ptr)
    }

    DeviceMemoryAllocator <|-- FwdDevMemAlloc : "Implements"
    FwdDevMemAlloc --> RawAllocator : "Uses"
    RawAllocator <|-- CudaRawAllocator : "Implements"
    RawAllocator <|-- CpuRawAllocator : "Implements"
    RawAllocator <|-- CambriconRawAllocator : "Implements"
```

Sources:
- [imperative/src/impl/interpreter/interpreter_impl.h:203-307](imperative/src/impl/interpreter/interpreter_impl.h:203-307)
- [src/core/include/megbrain/graph/cg.h:16-72](src/core/include/megbrain/graph/cg.h:16-72)
- [src/core/impl/comp_node/cuda/comp_node.cpp:52-76](src/core/impl/comp_node/cuda/comp_node.cpp:52-76)
- [src/core/impl/comp_node/cambricon/comp_node.cpp:38-66](src/core/impl/comp_node/cambricon/comp_node.cpp:38-66)

## Core Data Flow

The diagram below illustrates the flow of data and control through the MegEngine system:

```mermaid
flowchart TB
    subgraph "User Code"
        PyCode["Python User Code"]
    end

    subgraph "Python API"
        TensorAPI["Tensor API"]
        FunctionalAPI["Functional API"]
        ModuleAPI["Module API"]
        JITAPI["JIT API"]
    end

    subgraph "C++ Interface"
        TensorWrapper["TensorWrapper\nimperative/python/src/tensor.cpp"]
        ApplyOp["apply_op\nimperative/python/src/tensor.cpp"]
    end

    subgraph "Runtime"
        OpDef["OpDef\nimperative/src/include/megbrain/imperative/op_def.h"]
        Interpret["Interpreter\nimperative/src/impl/interpreter/interpreter_impl.cpp"]
        TensorInfo["TensorInfo\nimperative/src/impl/interpreter/tensor_info.h"]
    end

    subgraph "Execution"
        Dispatch["dispatch_kernel/dispatch_default_cpu"]
        WorkQueue["WorkQueue\nAsync Queue"]
        DeviceExec["Device Execution"]
    end

    subgraph "Device Abstraction"
        CompNode["CompNode\nsrc/core/include/megbrain/comp_node.h"]
        DeviceImpl["Device Implementation\n(CUDA, CPU, etc.)"]
    end

    PyCode --> TensorAPI
    PyCode --> FunctionalAPI
    PyCode --> ModuleAPI
    PyCode --> JITAPI

    TensorAPI --> TensorWrapper
    FunctionalAPI --> ApplyOp
    ModuleAPI --> ApplyOp
    JITAPI --> |"trace"| ApplyOp

    TensorWrapper --> Interpret
    ApplyOp --> OpDef
    OpDef --> Interpret

    Interpret --> TensorInfo
    Interpret --> Dispatch
    Dispatch --> WorkQueue
    WorkQueue --> DeviceExec

    DeviceExec --> CompNode
    CompNode --> DeviceImpl
```

Sources:
- [imperative/python/src/tensor.cpp](imperative/python/src/tensor.cpp)
- [imperative/src/impl/interpreter/interpreter_impl.cpp](imperative/src/impl/interpreter/interpreter_impl.cpp)
- [imperative/src/impl/interpreter/interpreter_impl.h](imperative/src/impl/interpreter/interpreter_impl.h)
- [src/core/include/megbrain/comp_node.h](src/core/include/megbrain/comp_node.h)

## Summary

MegEngine's architecture consists of interconnected components that work together to provide a complete deep learning framework:

1. **The Tensor System** provides the core data structure and user-facing API.

2. **The Interpreter System** handles the execution of operations in imperative mode.

3. **The Computing Graph System** enables graph-based execution with optimizations.

4. **The JIT Tracing System** captures operations for later optimization.

5. **The Device Abstraction Layer** provides a unified interface for different hardware devices.

6. **Memory Management Systems** optimize memory usage during execution.

These components are designed to be modular and extensible, allowing for easy addition of new features and optimizations.

---

# Page: Core APIs

# Core APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/core/tensor/array_method.py](imperative/python/megengine/core/tensor/array_method.py)
- [imperative/python/megengine/core/tensor/megbrain_graph.py](imperative/python/megengine/core/tensor/megbrain_graph.py)
- [imperative/python/megengine/core/tensor/utils.py](imperative/python/megengine/core/tensor/utils.py)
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
- [imperative/python/src/graph_rt.cpp](imperative/python/src/graph_rt.cpp)
- [imperative/python/src/graph_rt.h](imperative/python/src/graph_rt.h)
- [imperative/python/src/tensor.cpp](imperative/python/src/tensor.cpp)
- [imperative/python/src/tensor.h](imperative/python/src/tensor.h)
- [imperative/python/src/tensor_utils.cpp](imperative/python/src/tensor_utils.cpp)
- [imperative/python/src/tensor_utils.h](imperative/python/src/tensor_utils.h)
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

</details>



Core APIs in MegEngine provide the fundamental programming interfaces for tensor operations and deep learning computations. These APIs form the foundation upon which higher-level functionality is built, offering direct access to tensor manipulation, mathematical operations, and neural network functions.

This page focuses on the main programming interfaces in MegEngine, which include the Tensor system, Functional API, and related mechanisms for operation execution. For more details on the runtime system that powers these APIs, see [Runtime System](#3).

## Tensor System Architecture

The tensor system is the central data structure in MegEngine, with the `Tensor` class serving as the primary interface for users to create and manipulate multidimensional arrays.

```mermaid
classDiagram
    class Tensor {
        +shape: tuple or Tensor
        +device: CompNode
        +dtype: numpy.dtype
        +format: string
        +grad: Tensor
        +numpy() numpy.ndarray
        +detach() Tensor
        +_reset(other)
    }
    
    class ArrayMethodMixin {
        +__getitem__(index) Tensor
        +__setitem__(index, value)
        +sum(axis, keepdims) Tensor
        +mean(axis, keepdims) Tensor
        +reshape(shape) Tensor
        +transpose(axes) Tensor
    }
    
    class _Tensor {
        -_data: ValueRef
        +_set_format(format)
        +_as_format(format)
        +_dev_tensor() DeviceTensorND
    }
    
    Tensor --|> _Tensor : "Inherits"
    Tensor --|> ArrayMethodMixin : "Inherits"
```

The `Tensor` class inherits from two main components:
- `_Tensor`: A C++ wrapper providing core tensor functionality
- `ArrayMethodMixin`: Adds array-like operations such as indexing, reshaping, and basic statistical functions

Sources: [imperative/python/megengine/tensor.py](imperative/python/megengine/tensor.py), [imperative/python/megengine/core/tensor/array_method.py](imperative/python/megengine/core/tensor/array_method.py)

### Key Tensor Properties

- **shape**: Dimensions of the tensor (tuple or Tensor in symbolic mode)
- **device**: Device where the tensor is stored (e.g., CPU or GPU)
- **dtype**: Data type of the tensor (e.g., float32, int32)
- **format**: Memory format of the tensor (e.g., "default", "nchw", "nhwc")

Creating tensors is typically done through the `Tensor` constructor:

```python
# From Python data structures
x = Tensor([1, 2, 3])
y = Tensor([[1, 2], [3, 4]])

# With specified dtype and device
z = Tensor([1, 2, 3], dtype="float32", device="gpu0")
```

Sources: [imperative/python/megengine/tensor.py:72-140](imperative/python/megengine/tensor.py:72-140)

## Functional API Organization

The Functional API provides a comprehensive set of operations that can be applied to tensors. These operations are organized into logical modules based on their functionality.

```mermaid
graph TD
    subgraph "megengine.functional"
        FunctionalAPI["F (Functional API)"]
        
        Tensor["tensor.py\nTensor creation & manipulation"]
        Elemwise["elemwise.py\nElement-wise operations"]
        Math["math.py\nMathematical operations"]
        NN["nn.py\nNeural network operations"]
        Vision["vision.py\nComputer vision operations"]
        
        FunctionalAPI --> Tensor
        FunctionalAPI --> Elemwise
        FunctionalAPI --> Math
        FunctionalAPI --> NN
        FunctionalAPI --> Vision
    end
    
    subgraph "tensor.py"
        T1["reshape, transpose"]
        T2["zeros, ones, arange"]
        T3["concat, split, stack"]
        T4["broadcast_to, gather, scatter"]
    end
    
    subgraph "elemwise.py"
        E1["add, sub, mul, div"]
        E2["exp, log, sqrt, pow"]
        E3["greater, less, equal"]
    end
    
    subgraph "math.py"
        M1["sum, mean, max, min"]
        M2["matmul, norm, std"]
    end
    
    subgraph "nn.py"
        N1["conv2d, conv3d"]
        N2["max_pool2d, avg_pool2d"]
        N3["batch_norm, dropout"]
    end
    
    Tensor --> T1
    Tensor --> T2
    Tensor --> T3
    Tensor --> T4
    
    Elemwise --> E1
    Elemwise --> E2
    Elemwise --> E3
    
    Math --> M1
    Math --> M2
    
    NN --> N1
    NN --> N2
    NN --> N3
```

Sources: 
- [imperative/python/megengine/functional/tensor.py](imperative/python/megengine/functional/tensor.py)  
- [imperative/python/megengine/functional/elemwise.py](imperative/python/megengine/functional/elemwise.py)
- [imperative/python/megengine/functional/math.py](imperative/python/megengine/functional/math.py)
- [imperative/python/megengine/functional/nn.py](imperative/python/megengine/functional/nn.py)
- [imperative/python/megengine/functional/vision.py](imperative/python/megengine/functional/vision.py)

### Tensor Creation and Manipulation (tensor.py)

The tensor module provides functions for creating and manipulating tensors:

```python
import megengine.functional as F

# Creation functions
zeros = F.zeros((2, 3))  # Create tensor of zeros
ones = F.ones((2, 3))    # Create tensor of ones
x = F.arange(10)         # Create tensor with range of values
eye = F.eye(3)           # Create identity matrix

# Manipulation functions
y = F.reshape(x, (2, 5))     # Reshape tensor
z = F.transpose(y)           # Transpose tensor
c = F.concat([y, y], axis=0) # Concatenate tensors
```

Sources: [imperative/python/megengine/functional/tensor.py:64-646](imperative/python/megengine/functional/tensor.py:64-646)

### Element-wise Operations (elemwise.py)

Element-wise operations perform computations on corresponding elements in tensors:

```python
import megengine.functional as F
from megengine import tensor

a = tensor([1, 2, 3])
b = tensor([4, 5, 6])

# Arithmetic operations
c = F.add(a, b)      # [5, 7, 9]
d = F.mul(a, b)      # [4, 10, 18]

# Mathematical functions
e = F.exp(a)         # [2.718, 7.389, 20.086]
f = F.log(b)         # [1.386, 1.609, 1.792]

# Comparison operations
g = F.greater(b, a)  # [True, True, True]
```

Sources: [imperative/python/megengine/functional/elemwise.py:64-1014](imperative/python/megengine/functional/elemwise.py:64-1014)

### Mathematical Operations (math.py)

Mathematical operations include reductions, statistics, and linear algebra:

```python
import megengine.functional as F
from megengine import tensor

x = tensor([[1, 2, 3], [4, 5, 6]])

# Reduction operations
s = F.sum(x)           # 21
m = F.mean(x)          # 3.5
mx = F.max(x, axis=1)  # [3, 6]

# Linear algebra
y = tensor([[1, 2], [3, 4], [5, 6]])
z = F.matmul(x, y)     # [[22, 28], [49, 64]]
```

Sources: [imperative/python/megengine/functional/math.py:28-1100](imperative/python/megengine/functional/math.py:28-1100)

### Neural Network Operations (nn.py)

Neural network operations implement common layers and functions used in deep learning:

```python
import megengine.functional as F
import megengine as mge
import numpy as np

# Create input and weight tensors
x = mge.tensor(np.random.randn(1, 3, 32, 32))
w = mge.tensor(np.random.randn(16, 3, 3, 3))

# Convolution
y = F.nn.conv2d(x, w, stride=1, padding=1)

# Pooling
z = F.nn.max_pool2d(y, kernel_size=2, stride=2)

# Activation
a = F.nn.relu(z)
```

Sources: [imperative/python/megengine/functional/nn.py:63-1014](imperative/python/megengine/functional/nn.py:63-1014)

## Operation Execution System

MegEngine executes operations through a layered architecture that bridges Python interfaces with efficient C++ implementations.

```mermaid
sequenceDiagram
    participant User
    participant FunctionalAPI as "Functional API (F.add)"
    participant OpDef as "OpDef (Elemwise)"
    participant Apply as "apply function"
    participant Interpreter as "Interpreter (C++)"
    participant Device as "Device (CPU/GPU)"
    
    User->>FunctionalAPI: Call F.add(x, y)
    FunctionalAPI->>OpDef: Create operation definition
    FunctionalAPI->>Apply: Call apply(op, *inputs)
    Apply->>Interpreter: Execute operation
    Interpreter->>Device: Schedule computation
    Device-->>Interpreter: Return result
    Interpreter-->>Apply: Return output tensors
    Apply-->>FunctionalAPI: Return output tensors
    FunctionalAPI-->>User: Return result tensor
```

When a user calls a function like `F.add(x, y)` or any other operation:

1. The Functional API creates an operation definition (e.g., an `Elemwise` operation with mode `ADD`)
2. The operation and input tensors are passed to the `apply` function
3. The `apply` function uses the Interpreter to execute the operation
4. The Interpreter schedules the computation on the appropriate device
5. The result is wrapped in a new Tensor and returned to the user

Sources: 
- [imperative/python/src/tensor.cpp:82-158](imperative/python/src/tensor.cpp:82-158)
- [imperative/python/megengine/functional/elemwise.py:66-73](imperative/python/megengine/functional/elemwise.py:66-73)

### Internal Operation Flow

The operation execution system involves several key components working together:

```mermaid
graph TD
    subgraph "Python Layer"
        FuncAPI["Functional API (F.add)"]
        PyTensor["Python Tensor"]
    end
    
    subgraph "C++ Layer"
        OpDef["OpDef (Operation Definition)"]
        Apply["apply function"]
        Interpreter["Interpreter"]
        ValueRef["ValueRef (Tensor Reference)"]
        DevTensor["DeviceTensorND (Storage)"]
    end
    
    FuncAPI --> OpDef --> Apply
    PyTensor --> ValueRef
    Apply --> Interpreter
    Interpreter --> ValueRef
    ValueRef --> DevTensor
```

This layered architecture allows for:

1. A clean Python API for users
2. Efficient C++ implementation for performance
3. Device-agnostic execution (same API works on CPU and GPU)
4. Support for both imperative (immediate) and symbolic (traced) execution

Sources: 
- [imperative/python/src/tensor.h:38-70](imperative/python/src/tensor.h:38-70)
- [imperative/python/src/tensor.cpp:82-158](imperative/python/src/tensor.cpp:82-158)

## Tracing System

MegEngine includes a tracing system for capturing operation sequences and optimizing them for better performance.

```mermaid
sequenceDiagram
    participant User
    participant TraceDecorator as "@trace"
    participant ActiveTrace as "active_trace"
    participant FunctionalAPI as "F.add, F.relu, etc."
    participant TraceImpl as "Trace C++ implementation"
    participant Graph as "Computing Graph"
    
    User->>TraceDecorator: Apply @trace to function
    User->>TraceDecorator: Call traced function
    TraceDecorator->>ActiveTrace: Set current trace
    TraceDecorator->>TraceImpl: Enter tracing mode
    
    loop For each operation in function
        User->>FunctionalAPI: Call operation
        FunctionalAPI->>TraceImpl: Record operation
        TraceImpl->>Graph: Add to computation graph
        TraceImpl-->>FunctionalAPI: Return symbolic tensor
        FunctionalAPI-->>User: Return result
    end
    
    TraceDecorator->>TraceImpl: Exit tracing mode
    TraceImpl->>TraceDecorator: Compile graph
    TraceDecorator->>ActiveTrace: Clear current trace
    TraceDecorator->>User: Return compiled function
```

The tracing system works by:

1. Applying the `@trace` decorator to a function
2. On first call, recording all tensor operations into a graph
3. Compiling the graph into an optimized execution plan
4. On subsequent calls, bypassing Python interpretation and executing the compiled graph

This significantly improves performance, especially for complex computations with many operations.

Sources: 
- [imperative/python/megengine/jit/tracing.py:96-606](imperative/python/megengine/jit/tracing.py:96-606)

### Using the Tracing System

```python
from megengine.jit import trace
import megengine.functional as F
from megengine import tensor

@trace
def computation(x, y):
    z = F.add(x, y)
    return F.relu(z)

# First call traces and compiles
result1 = computation(tensor([1, -2, 3]), tensor([2, 2, -5]))

# Subsequent calls use compiled version (faster)
result2 = computation(tensor([4, -1, 2]), tensor([1, 3, -3]))
```

The tracing system integrates with the Core APIs by intercepting calls to the Functional API and recording them instead of executing them immediately. This allows the system to construct a computational graph that can be optimized and executed efficiently.

Sources: 
- [imperative/python/megengine/jit/tracing.py:96-138](imperative/python/megengine/jit/tracing.py:96-138)
- [imperative/python/megengine/jit/tracing.py:349-370](imperative/python/megengine/jit/tracing.py:349-370)

## Integration with Computing Graph

Beyond the immediate Core APIs, MegEngine provides a Computing Graph system that enables more advanced graph manipulation and optimization. This system is accessible through the `megbrain_graph` module.

```mermaid
graph TD
    subgraph "Core APIs"
        Tensor["Tensor"]
        FunctionalAPI["Functional API"]
        Apply["apply function"]
    end
    
    subgraph "Computing Graph"
        Graph["Graph class"]
        VarNode["VarNode\n(variable in graph)"]
        OpNode["OpNode\n(operation in graph)"]
        Compile["compile()"]
        Execute["execute()"]
    end
    
    Tensor -.-> VarNode
    FunctionalAPI -.-> OpNode
    Apply -.-> Graph
    
    Graph --> VarNode
    Graph --> OpNode
    Graph --> Compile
    Compile --> Execute
```

The Computing Graph system allows for:

1. Explicit graph construction and manipulation
2. Advanced optimizations
3. Fine-grained control over execution
4. Serialization and deserialization of models

This system is primarily used internally by the tracing mechanism but can also be used directly for more advanced use cases.

Sources: 
- [imperative/python/megengine/core/tensor/megbrain_graph.py:32-132](imperative/python/megengine/core/tensor/megbrain_graph.py:32-132)
- [imperative/python/src/graph_rt.cpp:16-87](imperative/python/src/graph_rt.cpp:16-87)

## Building Complex Models with Core APIs

While the Core APIs provide the fundamental building blocks, most users will build complex models using the higher-level Module API ([Module API](#2.3)). However, understanding the Core APIs is essential for:

1. Implementing custom operations not available in the standard library
2. Optimizing performance-critical code
3. Understanding and debugging model behavior
4. Extending MegEngine's functionality

A simple example combining various Core APIs:

```python
import megengine.functional as F
from megengine import tensor
from megengine.jit import trace

# Define a simple network using Core APIs
@trace
def simple_network(x, w1, w2, b1, b2):
    # First layer: Linear + ReLU
    h = F.matmul(x, w1) + b1
    h = F.nn.relu(h)
    
    # Second layer: Linear + Softmax
    logits = F.matmul(h, w2) + b2
    probs = F.nn.softmax(logits)
    
    return probs

# Create parameters
x = tensor(np.random.randn(32, 784))  # Batch of 32 inputs
w1 = tensor(np.random.randn(784, 128))
b1 = tensor(np.random.randn(128))
w2 = tensor(np.random.randn(128, 10))
b2 = tensor(np.random.randn(10))

# Run the network
output = simple_network(x, w1, w2, b1, b2)
```

## Conclusion

The Core APIs in MegEngine provide the fundamental building blocks for deep learning computation. By understanding these APIs, you can effectively work with the tensor system, apply operations through the Functional API, and leverage features like tracing for improved performance.

While higher-level APIs like the Module API build on these foundations, the Core APIs give you the flexibility and control needed for more advanced use cases and customization.

Sources:
- [imperative/python/megengine/tensor.py](imperative/python/megengine/tensor.py)
- [imperative/python/megengine/functional/tensor.py](imperative/python/megengine/functional/tensor.py)
- [imperative/python/megengine/functional/elemwise.py](imperative/python/megengine/functional/elemwise.py)
- [imperative/python/megengine/functional/math.py](imperative/python/megengine/functional/math.py)
- [imperative/python/megengine/functional/nn.py](imperative/python/megengine/functional/nn.py)
- [imperative/python/src/tensor.cpp](imperative/python/src/tensor.cpp)
- [imperative/python/megengine/jit/tracing.py](imperative/python/megengine/jit/tracing.py)

---

# Page: Functional API

# Functional API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/core/tensor/array_method.py](imperative/python/megengine/core/tensor/array_method.py)
- [imperative/python/megengine/core/tensor/utils.py](imperative/python/megengine/core/tensor/utils.py)
- [imperative/python/megengine/functional/elemwise.py](imperative/python/megengine/functional/elemwise.py)
- [imperative/python/megengine/functional/math.py](imperative/python/megengine/functional/math.py)
- [imperative/python/megengine/functional/nn.py](imperative/python/megengine/functional/nn.py)
- [imperative/python/megengine/functional/tensor.py](imperative/python/megengine/functional/tensor.py)
- [imperative/python/megengine/functional/vision.py](imperative/python/megengine/functional/vision.py)
- [imperative/python/megengine/module/conv.py](imperative/python/megengine/module/conv.py)
- [imperative/python/src/tensor_utils.cpp](imperative/python/src/tensor_utils.cpp)
- [imperative/python/src/tensor_utils.h](imperative/python/src/tensor_utils.h)
- [imperative/python/test/helpers/utils.py](imperative/python/test/helpers/utils.py)
- [imperative/python/test/unit/core/test_indexing_op.py](imperative/python/test/unit/core/test_indexing_op.py)
- [imperative/python/test/unit/functional/test_elemwise.py](imperative/python/test/unit/functional/test_elemwise.py)
- [imperative/python/test/unit/functional/test_functional.py](imperative/python/test/unit/functional/test_functional.py)
- [imperative/python/test/unit/functional/test_tensor.py](imperative/python/test/unit/functional/test_tensor.py)
- [imperative/python/test/unit/module/test_activation.py](imperative/python/test/unit/module/test_activation.py)
- [imperative/python/test/unit/module/test_conv.py](imperative/python/test/unit/module/test_conv.py)
- [imperative/src/impl/ops/concatenate.cpp](imperative/src/impl/ops/concatenate.cpp)
- [imperative/src/impl/ops/subtensor.cpp](imperative/src/impl/ops/subtensor.cpp)

</details>



The Functional API in MegEngine provides a collection of tensor operations that enable direct manipulation of tensors without requiring the use of Module classes. It serves as the foundation for building neural networks by offering a comprehensive set of mathematical, neural network, tensor manipulation, and computer vision operations.

For information about building neural networks with predefined modules, see [Module API](#2.3).

## Overview of the Functional API

The MegEngine Functional API is organized into several specialized modules, each containing related operations:

```mermaid
graph TD
    subgraph "MegEngine Functional API Modules"
        F["functional/__init__.py"] --> |imports| T["tensor.py<br>Basic tensor operations"]
        F --> |imports| E["elemwise.py<br>Element-wise operations"]
        F --> |imports| M["math.py<br>Mathematical operations"]
        F --> |imports| N["nn.py<br>Neural network operations"]
        F --> |imports| V["vision.py<br>Computer vision operations"]
        F --> |imports| D["distributed.py<br>Distributed operations"]
        F --> |imports| O["Other specialized modules"]
    end

    T --> Core["Core Tensor API"]
    E --> Core
    M --> Core
    N --> Core
    V --> Core
```

Sources: [imperative/python/megengine/functional/tensor.py:1-65](), [imperative/python/megengine/functional/elemwise.py:1-63](), [imperative/python/megengine/functional/math.py:1-51](), [imperative/python/megengine/functional/nn.py:1-110](), [imperative/python/megengine/functional/vision.py:1-31]()

## Execution Flow

When a functional API operation is called, it follows this general execution path:

```mermaid
flowchart TD
    A["Python Function Call<br>F.operation(...)"] --> B["Convert Python values to Tensors<br>convert_inputs()"]
    B --> C["Create operator instance<br>builtin.OperatorType()"]
    C --> D["Apply operator to inputs<br>apply(op, *inputs)"]
    D --> E["Handle type promotion<br>dtype_promotion()"]
    D --> F["Compute on appropriate device<br>comp_node()"]
    E --> G["Return output Tensor(s)"]
    F --> G
```

Sources: [imperative/python/megengine/core/tensor/utils.py:41-57](), [imperative/python/src/tensor_utils.cpp:97-177](), [imperative/python/src/tensor_utils.cpp:179-221]()

## Core Tensor Operations

The tensor operations module (`tensor.py`) provides functions for creating, manipulating, and transforming tensors.

### Tensor Creation Functions

These functions create new tensors with specific values or patterns:

| Function | Description | Example |
|----------|-------------|---------|
| `zeros` | Creates a tensor filled with zeros | `F.zeros((2, 3))` |
| `ones` | Creates a tensor filled with ones | `F.ones((2, 3))` |
| `full` | Creates a tensor filled with a specific value | `F.full((2, 3), 5)` |
| `arange` | Creates a 1D tensor with evenly spaced values | `F.arange(0, 10, 2)` |
| `linspace` | Creates a 1D tensor with linearly spaced values | `F.linspace(0, 1, 5)` |
| `eye` | Creates a 2D identity matrix | `F.eye(3)` |
| `zeros_like` | Creates a tensor of zeros with the same shape as the input | `F.zeros_like(x)` |
| `ones_like` | Creates a tensor of ones with the same shape as the input | `F.ones_like(x)` |
| `full_like` | Creates a tensor of specific value with same shape as input | `F.full_like(x, 5)` |

Sources: [imperative/python/megengine/functional/tensor.py:67-150](), [imperative/python/megengine/functional/tensor.py:184-215](), [imperative/python/megengine/functional/tensor.py:282-536](), [imperative/python/test/unit/functional/test_tensor.py:20-37]()

### Tensor Manipulation Functions

These functions change the shape or organization of existing tensors:

| Function | Description | Example |
|----------|-------------|---------|
| `reshape` | Reshapes a tensor into a new shape | `F.reshape(x, (2, 3))` |
| `transpose` | Permutes dimensions of a tensor | `F.transpose(x, (1, 0))` |
| `concat` | Concatenates tensors along a dimension | `F.concat([x, y], axis=0)` |
| `stack` | Stacks tensors along a new dimension | `F.stack([x, y], axis=0)` |
| `split` | Splits a tensor into chunks | `F.split(x, 3, axis=0)` |
| `squeeze` | Removes dimensions of size 1 | `F.squeeze(x, axis=0)` |
| `expand_dims` | Adds a dimension of size 1 | `F.expand_dims(x, axis=0)` |
| `broadcast_to` | Broadcasts tensor to a new shape | `F.broadcast_to(x, (2, 3, 4))` |

Sources: [imperative/python/megengine/functional/tensor.py:540-907](), [imperative/python/test/unit/functional/test_tensor.py:81-298]()

### Tensor Indexing and Slicing

MegEngine supports NumPy-like indexing and slicing operations:

```python
# Get a slice of a tensor
x = F.arange(10).reshape(2, 5)
y = x[0, 1:3]  # Gets elements at indices 1, 2 from the first row

# Advanced indexing
indices = F.tensor([0, 1])
y = F.gather(x, 1, indices)  # Gathers elements along axis 1 using indices
```

Sources: [imperative/python/megengine/functional/tensor.py:660-822](), [imperative/python/test/unit/core/test_indexing_op.py:1-75]()

## Element-wise Operations

The element-wise module (`elemwise.py`) provides functions that apply operations to each element of tensors.

### Arithmetic Operations

| Function | Description | Example |
|----------|-------------|---------|
| `add` | Element-wise addition | `F.add(x, y)` |
| `sub` | Element-wise subtraction | `F.sub(x, y)` |
| `mul` | Element-wise multiplication | `F.mul(x, y)` |
| `div` | Element-wise division | `F.div(x, y)` |
| `pow` | Element-wise power | `F.pow(x, y)` |
| `floor_div` | Element-wise floor division | `F.floor_div(x, y)` |
| `mod` | Element-wise modulus | `F.mod(x, y)` |
| `abs` | Element-wise absolute value | `F.abs(x)` |
| `neg` | Element-wise negation | `F.neg(x)` |

Sources: [imperative/python/megengine/functional/elemwise.py:74-628](), [imperative/python/test/unit/functional/test_elemwise.py:17-90]()

### Mathematical Functions

| Function | Description | Example |
|----------|-------------|---------|
| `exp` | Element-wise exponential | `F.exp(x)` |
| `log` | Element-wise natural logarithm | `F.log(x)` |
| `sqrt` | Element-wise square root | `F.sqrt(x)` |
| `sin`, `cos`, `tan` | Trigonometric functions | `F.sin(x)` |
| `asin`, `acos`, `atan` | Inverse trigonometric functions | `F.asin(x)` |
| `sinh`, `cosh`, `tanh` | Hyperbolic functions | `F.sinh(x)` |
| `round`, `floor`, `ceil` | Rounding functions | `F.round(x)` |

Sources: [imperative/python/megengine/functional/elemwise.py:629-1065](), [imperative/python/test/unit/functional/test_elemwise.py:91-170]()

## Mathematical Operations

The math module (`math.py`) provides more complex mathematical operations than simple element-wise functions.

### Reduction Operations

| Function | Description | Example |
|----------|-------------|---------|
| `sum` | Sum of tensor elements | `F.sum(x, axis=0)` |
| `prod` | Product of tensor elements | `F.prod(x, axis=0)` |
| `mean` | Mean of tensor elements | `F.mean(x, axis=0)` |
| `var` | Variance of tensor elements | `F.var(x, axis=0)` |
| `std` | Standard deviation of tensor elements | `F.std(x, axis=0)` |
| `min` | Minimum of tensor elements | `F.min(x, axis=0)` |
| `max` | Maximum of tensor elements | `F.max(x, axis=0)` |

Sources: [imperative/python/megengine/functional/math.py:150-425](), [imperative/python/test/unit/functional/test_functional.py:107-180]()

### Linear Algebra Operations

| Function | Description | Example |
|----------|-------------|---------|
| `matmul` | Matrix multiplication | `F.matmul(x, y)` |
| `matinv` | Matrix inverse | `F.matinv(x)` |
| `dot` | Dot product | `F.dot(x, y)` |
| `norm` | Vector/matrix norm | `F.norm(x)` |

Sources: [imperative/python/megengine/functional/math.py:566-649](), [imperative/python/test/unit/functional/test_functional.py:129-197]()

## Neural Network Operations

The nn module (`nn.py`) provides functions commonly used in neural networks.

### Convolution Operations

```mermaid
flowchart LR
    subgraph "Convolution Operations Flow"
        A["F.nn.conv2d(inp, weight, bias, ...)"] --> B["Get execution parameters"]
        B --> C["Apply convolution with builtin.Convolution op"]
        C --> D["Add bias (if provided)"]
        D --> E["Return output tensor"]
    end
```

| Function | Description | Parameters |
|----------|-------------|------------|
| `conv1d` | 1D convolution | `inp, weight, bias, stride, padding, dilation, groups` |
| `conv2d` | 2D convolution | `inp, weight, bias, stride, padding, dilation, groups` |
| `conv3d` | 3D convolution | `inp, weight, bias, stride, padding, dilation, groups` |
| `conv_transpose2d` | 2D transposed convolution | `inp, weight, bias, stride, padding, output_padding, dilation, groups` |
| `local_conv2d` | 2D locally connected convolution | `inp, weight, bias, stride, padding, dilation` |

Sources: [imperative/python/megengine/functional/nn.py:132-571](), [imperative/python/module/conv.py:1-195](), [imperative/python/test/unit/module/test_conv.py:1-28]()

### Pooling Operations

| Function | Description | Parameters |
|----------|-------------|------------|
| `max_pool2d` | 2D max pooling | `inp, kernel_size, stride, padding` |
| `avg_pool2d` | 2D average pooling | `inp, kernel_size, stride, padding, mode` |
| `adaptive_max_pool2d` | 2D adaptive max pooling | `inp, output_shape` |
| `adaptive_avg_pool2d` | 2D adaptive average pooling | `inp, output_shape` |

Sources: [imperative/python/megengine/functional/nn.py:669-796](), [imperative/python/test/unit/functional/test_functional.py:449-509]()

### Activation Functions

| Function | Description | Example |
|----------|-------------|---------|
| `relu` | Rectified Linear Unit | `F.relu(x)` |
| `sigmoid` | Sigmoid function | `F.sigmoid(x)` |
| `tanh` | Hyperbolic tangent | `F.tanh(x)` |
| `leaky_relu` | Leaky ReLU | `F.leaky_relu(x, negative_slope=0.01)` |
| `softmax` | Softmax function | `F.softmax(x, axis=1)` |
| `gelu` | Gaussian Error Linear Unit | `F.gelu(x)` |
| `prelu` | Parametric ReLU | `F.prelu(x, y)` |

Sources: [imperative/python/megengine/functional/nn.py:838-1046](), [imperative/python/test/unit/module/test_activation.py:1-34]()

### Normalization Functions

| Function | Description | Parameters |
|----------|-------------|------------|
| `batch_norm` | Batch normalization | `inp, weight, bias, mean, var, eps, training` |
| `layer_norm` | Layer normalization | `inp, normalized_shape, weight, bias, eps` |
| `instance_norm` | Instance normalization | `inp, affine, weight, bias, eps` |
| `group_norm` | Group normalization | `inp, num_groups, affine, weight, bias, eps` |

Sources: [imperative/python/megengine/functional/nn.py:1048-1302]()

### Linear Operation

The `linear` function implements a fully-connected layer:

```python
def linear(
    inp: Tensor, weight: Tensor, bias: Optional[Tensor] = None, compute_mode="default",
) -> Tensor:
    """Applies a linear transformation to the input tensor.

    Args:
        inp: input tensor with shape `(N, in_features)`.
        weight: weight with shape `(out_features, in_features)`.
        bias: bias with shape `(out_features,)`.
    """
    compute_mode = _config._get_actual_op_param(compute_mode, _config.__compute_mode)
    ret = _matmul(inp, weight, transpose_b=True, compute_mode=compute_mode)
    if bias is not None:
        if amp._enabled:
            bias = bias.astype("float16")
        ret += bias
    return ret
```

Sources: [imperative/python/megengine/functional/nn.py:132-150]()

## Computer Vision Operations

The vision module (`vision.py`) provides functions specifically designed for computer vision tasks.

### Image Transformation Functions

| Function | Description | Parameters |
|----------|-------------|------------|
| `warp_affine` | Applies an affine transformation | `inp, weight, output_shape, ...` |
| `warp_perspective` | Applies a perspective transformation | `inp, weight, output_shape, ...` |
| `remap` | Applies arbitrary mapping to pixels | `inp, map_xy, ...` |
| `resize` | Resizes images | `inp, size, ...` |
| `interpolate` | Interpolates images to a new size | `inp, size, mode, ...` |

Sources: [imperative/python/megengine/functional/vision.py:644-883](), [imperative/python/test/unit/functional/test_functional.py:537-617]()

### Region of Interest (ROI) Operations

| Function | Description | Parameters |
|----------|-------------|------------|
| `roi_pooling` | Applies ROI pooling | `inp, rois, output_shape, mode, scale` |
| `roi_align` | Applies ROI align | `inp, rois, output_shape, mode, spatial_scale, sample_points, aligned` |

Sources: [imperative/python/megengine/functional/vision.py:91-211](), [imperative/python/test/unit/functional/test_functional.py:250-325]()

## Implementation Details

The Functional API is implemented as a Python interface over lower-level C++ operations. The functions generally follow this pattern:

1. The Python function in the Functional API accepts tensor inputs and parameters
2. The function converts input parameters to appropriate types and formats
3. A low-level operator is created (usually from `builtin` operators)
4. The `apply` function is called with the operator and the inputs
5. The resulting tensor(s) are returned

```mermaid
flowchart TB
    subgraph "User Code"
        A["User calls F.nn.conv2d(...)"]
    end
    
    subgraph "Python Implementation"
        B["conv2d function in nn.py"]
        C["Parameter processing and checking"]
        D["Create builtin.Convolution operator"]
    end
    
    subgraph "C++ Core"
        E["apply function"]
        F["Imperative execution engine"]
        G["Tensor computation"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> |"Return output tensor"| A
```

Sources: [imperative/python/megengine/functional/nn.py:132-571](), [imperative/python/src/tensor_utils.cpp:41-243](), [imperative/python/megengine/core/tensor/utils.py:41-57]()

## Type Promotion and Conversion

The Functional API handles type promotion and conversion automatically:

1. When operations involve tensors of different data types, type promotion rules determine the output type
2. Scalar values are automatically converted to tensors
3. Device placement is handled based on input tensors or explicit device specifications

```python
# Example of automatic type promotion
x = F.tensor([1, 2, 3], dtype="int32")
y = F.tensor([0.5, 1.5, 2.5], dtype="float32")
z = F.add(x, y)  # Result will be float32
```

Sources: [imperative/python/megengine/core/tensor/utils.py:66-95](), [imperative/python/src/tensor_utils.cpp:97-177]()

## Integration with Other MegEngine Components

The Functional API integrates with other MegEngine components:

1. It serves as the building blocks for the Module API
2. It can be used with the automatic differentiation system for gradient computation
3. It works with the JIT compilation system for optimized execution
4. It supports both CPU and GPU execution

Most higher-level APIs in MegEngine, such as the Module API, use the Functional API internally to implement their operations.

Sources: [imperative/python/module/conv.py:1-195](), [imperative/python/test/unit/functional/test_functional.py:1-60]()

---

# Page: Tensor System

# Tensor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/core/tensor/megbrain_graph.py](imperative/python/megengine/core/tensor/megbrain_graph.py)
- [imperative/python/megengine/jit/__init__.py](imperative/python/megengine/jit/__init__.py)
- [imperative/python/megengine/jit/tracing.py](imperative/python/megengine/jit/tracing.py)
- [imperative/python/megengine/tensor.py](imperative/python/megengine/tensor.py)
- [imperative/python/megengine/traced_module/serialization.py](imperative/python/megengine/traced_module/serialization.py)
- [imperative/python/megengine/utils/comp_graph_tools.py](imperative/python/megengine/utils/comp_graph_tools.py)
- [imperative/python/src/graph_rt.cpp](imperative/python/src/graph_rt.cpp)
- [imperative/python/src/graph_rt.h](imperative/python/src/graph_rt.h)
- [imperative/python/src/helper.h](imperative/python/src/helper.h)
- [imperative/python/src/imperative_rt.cpp](imperative/python/src/imperative_rt.cpp)
- [imperative/python/src/numpy_dtypes.cpp](imperative/python/src/numpy_dtypes.cpp)
- [imperative/python/src/numpy_dtypes.h](imperative/python/src/numpy_dtypes.h)
- [imperative/python/src/tensor.cpp](imperative/python/src/tensor.cpp)
- [imperative/python/src/tensor.h](imperative/python/src/tensor.h)
- [imperative/python/test/unit/core/test_megbrain_graph.py](imperative/python/test/unit/core/test_megbrain_graph.py)
- [imperative/python/test/unit/core/test_serialization.py](imperative/python/test/unit/core/test_serialization.py)
- [imperative/python/test/unit/core/test_tensor_wrapper.py](imperative/python/test/unit/core/test_tensor_wrapper.py)
- [imperative/python/test/unit/jit/test_tracing.py](imperative/python/test/unit/jit/test_tracing.py)
- [imperative/src/impl/op_def.cpp](imperative/src/impl/op_def.cpp)
- [imperative/src/impl/op_trait.cpp](imperative/src/impl/op_trait.cpp)
- [imperative/src/impl/op_trait.h](imperative/src/impl/op_trait.h)
- [imperative/src/impl/ops/batch_norm.cpp](imperative/src/impl/ops/batch_norm.cpp)
- [imperative/src/impl/ops/broadcast.cpp](imperative/src/impl/ops/broadcast.cpp)
- [imperative/src/impl/ops/cond_take.cpp](imperative/src/impl/ops/cond_take.cpp)
- [imperative/src/impl/ops/elemwise.cpp](imperative/src/impl/ops/elemwise.cpp)
- [imperative/src/impl/ops/reduce.cpp](imperative/src/impl/ops/reduce.cpp)
- [imperative/src/impl/ops/tensor_manip.cpp](imperative/src/impl/ops/tensor_manip.cpp)
- [imperative/src/impl/physical_tensor.cpp](imperative/src/impl/physical_tensor.cpp)
- [imperative/src/impl/proxy_graph.cpp](imperative/src/impl/proxy_graph.cpp)
- [imperative/src/impl/proxy_graph.h](imperative/src/impl/proxy_graph.h)
- [imperative/src/impl/proxy_graph_detail.cpp](imperative/src/impl/proxy_graph_detail.cpp)
- [imperative/src/include/megbrain/imperative/op_def.h](imperative/src/include/megbrain/imperative/op_def.h)
- [imperative/src/include/megbrain/imperative/physical_tensor.h](imperative/src/include/megbrain/imperative/physical_tensor.h)
- [imperative/src/include/megbrain/imperative/proxy_graph_detail.h](imperative/src/include/megbrain/imperative/proxy_graph_detail.h)

</details>



The Tensor System is the fundamental data structure in MegEngine that represents multi-dimensional arrays. This document describes the architecture and implementation of tensors, explaining how they bridge Python and C++ code, manage memory, handle different devices, and support operations.

For information about the Functional API that operates on tensors, see [Functional API](#2.1). For the Module API that builds neural networks using tensors, see [Module API](#2.3).

## Core Architecture

The Tensor system in MegEngine has a layered architecture with Python and C++ components working together:

```mermaid
classDiagram
    class "Python Tensor" {
        +numpy(): ndarray
        +shape: tuple
        +dtype: dtype
        +device: string
        +format: string
        +detach()
        +to(device)
    }
    
    class "TensorWrapper" {
        -m_tensor: Tensor*
        +shape()
        +dtype()
        +device()
        +format()
        +numpy()
        +reset()
        +detach()
    }
    
    class "C++ Tensor" {
        -m_data: ValueRef
        -m_name: string
        +copy()
        +dtype()
        +comp_node()
        +shape()
        +format()
        +numpy()
    }
    
    class "Physical Tensor" {
        +layout: TensorLayout
        +dev_tensor(): DeviceTensorND
        +get_value(): HostTensorND
    }
    
    class "BlobPtr" {
        +raw_ptr(): void*
        +offset(): size_t
        +size(): size_t
    }
    
    "Python Tensor" --> "TensorWrapper" : wraps
    "TensorWrapper" --> "C++ Tensor" : contains
    "C++ Tensor" --> "ValueRef" : references
    "ValueRef" --> "Physical Tensor" : points to
    "Physical Tensor" --> "BlobPtr" : uses for storage
```

Sources: [imperative/python/megengine/tensor.py:22-224](). [imperative/python/src/tensor.cpp:63-296](). [imperative/python/src/tensor.h:38-91](). [imperative/src/impl/physical_tensor.cpp:34-105]().

### Python-C++ Bridge

The Tensor system bridges Python and C++ with several key components:

1. The `Tensor` class in Python (`megengine.tensor.Tensor`) provides the user-facing interface
2. `TensorWrapper` in C++ connects Python to the native implementation
3. The C++ `Tensor` class manages tensor data and operations

This design allows MegEngine to provide a Pythonic interface while leveraging C++ for performance.

```mermaid
flowchart TD
    PyUser["Python User Code"] --> PyTensor["megengine.tensor.Tensor"]
    PyTensor --> TensorWrapper["TensorWrapper\nimperative/python/src/tensor.cpp"]
    TensorWrapper --> CPPTensor["C++ Tensor\nimperative/python/src/tensor.h"]
    CPPTensor --> ValueRef["ValueRef"]
    ValueRef --> PhysicalTensor["Physical Tensor\nimperative/src/impl/physical_tensor.cpp"]
    PhysicalTensor --> DeviceTensor["DeviceTensorND"]
    PhysicalTensor --> HostTensor["HostTensorND"]
    
    subgraph "Python Layer"
        PyUser
        PyTensor
    end
    
    subgraph "C++/Python Bridge"
        TensorWrapper
    end
    
    subgraph "C++ Implementation"
        CPPTensor
        ValueRef
        PhysicalTensor
        DeviceTensor
        HostTensor
    end
```

Sources: [imperative/python/megengine/tensor.py:22-62](). [imperative/python/src/tensor.cpp:63-98](). [imperative/python/src/tensor.h:38-43]().

## Tensor Storage and Memory Management

Tensors in MegEngine have a sophisticated memory management system that handles:
- Memory allocation on different devices
- Data transfer between host and device memory
- Lazy evaluation and asynchronous operations

### Storage Hierarchy

```mermaid
flowchart TD
    TensorObj["Tensor Object"] --> TensorStorage["Tensor Storage"]
    TensorStorage --> DeviceStorage["Device Memory\n(DeviceTensorND)"]
    TensorStorage --> HostStorage["Host Memory\n(HostTensorND)"]
    
    DeviceStorage --> BlobManager["Blob Manager"]
    HostStorage --> BlobManager
    
    BlobManager --> MemPool["Memory Pool\nper device"]
    MemPool --> CompNode["CompNode\n(Physical Device)"]
    
    subgraph "MegEngine Memory Management"
        BlobManager
        MemPool
    end
```

Sources: [imperative/src/impl/physical_tensor.cpp:34-130](). [imperative/src/include/megbrain/imperative/physical_tensor.h:25-63]().

### Device Management

Tensors can exist on various devices (CPU, GPU), with each device represented by a `CompNode`. The system handles:

1. Transparent data movement between devices
2. Automatic memory management across devices
3. Device-specific optimizations

```mermaid
flowchart LR
    TensorObj["Tensor"] --> CN["CompNode"]
    CN --> CPU["CPU Devices"]
    CN --> GPU["CUDA Devices"]
    CN --> Other["Other Devices\n(e.g. ATLAS)"]
    
    TensorObj -- "to(device)" --> Transfer["Device Transfer"]
    Transfer --> NewTensor["New Tensor\non Target Device"]
```

Sources: [imperative/python/megengine/tensor.py:198-208](). [imperative/python/src/tensor.cpp:449-486]().

## Tensor Operations and Dispatch System

Operations on tensors are implemented through an extensible system of operation definitions (`OpDef`) and traits.

### Operation Dispatch Flow

```mermaid
flowchart TD
    PyOp["Python Operation\ne.g., tensor + tensor"] --> Apply["apply()"]
    Apply --> OpDef["OpDef\ne.g., Elemwise(ADD)"]
    OpDef --> DispatchMode["decide_dispatch_mode()"]
    
    DispatchMode -- "Small tensors" --> CPU["DEFAULT_CPU"]
    DispatchMode -- "Large tensors\nor device computation" --> Kernel["KERNEL"]
    
    CPU --> Host["apply_on_physical_tensor()"]
    Kernel --> Device["apply_on_device_tensornd()"]
    
    Host --> ResultTensor["Result Tensor"]
    Device --> ResultTensor
```

Sources: [imperative/src/include/megbrain/imperative/op_def.h:24-70](). [imperative/src/impl/op_def.cpp:25-35](). [imperative/src/impl/ops/elemwise.cpp:74-87]().

### Operation Traits System

MegEngine uses a trait system to define behaviors for different operations:

```mermaid
classDiagram
    class OpDef {
        +trait(): OpTrait*
        +decide_dispatch_mode()
        +apply_on_physical_tensor()
        +apply_on_device_tensornd()
        +infer_output_attrs_fallible()
    }
    
    class OpTrait {
        +make_from_op_node()
        +decide_dispatch_mode()
        +apply_on_physical_tensor()
        +apply_on_var_node()
        +infer_output_attrs_fallible()
    }
    
    class Elemwise {
        +mode: Mode
    }
    
    class Reduce {
        +param: Param
        +keepdim: bool
    }
    
    class Broadcast {
        +shape: vector~size_t~
    }
    
    OpDef <|-- Elemwise
    OpDef <|-- Reduce
    OpDef <|-- Broadcast
    
    OpDef --> OpTrait : uses
```

Sources: [imperative/src/include/megbrain/imperative/op_def.h:18-86](). [imperative/src/impl/op_trait.h:1-38](). [imperative/src/impl/ops/elemwise.cpp:15-25]().

## Tensor Shape and Format Handling

MegEngine provides flexible handling of tensor shapes and memory formats:

### Shape System

```mermaid
flowchart TD
    TensorShape["Tensor Shape\nRepresentation"] --> StaticShape["Static Shape\nfixed dimensions"]
    TensorShape --> SymbolicShape["Symbolic Shape\n(during tracing)"]
    
    StaticShape -- "reshape()" --> NewShape["New Tensor\nwith Different Shape"]
    SymbolicShape -- "GetVarShape" --> ShapeTensor["Shape Tensor"]
    
    SubgraphOp["Subgraph Operator"] -- "infer_shape()" --> OutputShape["Output Tensor Shapes"]
```

Sources: [imperative/python/megengine/tensor.py:92-108](). [imperative/src/impl/ops/tensor_manip.cpp:10-56]().

### Memory Format

Tensors can have different memory layouts, which affects performance on different devices:

```mermaid
flowchart LR
    Tensor --> Format["Format"]
    Format --> Default["DEFAULT"]
    Format --> NCHW["NCHW\n(image data)"]
    Format --> NHWC["NHWC\n(image data)"]
    
    Tensor -- "tensor.format = 'nhwc'" --> FormatChange["Format Change"]
    FormatChange --> NewTensor["Tensor with\nNew Format"]
```

Sources: [imperative/python/megengine/tensor.py:131-142](). [imperative/python/src/tensor.cpp:990-994]().

## DType System

MegEngine supports various data types for tensors:

| Data Type | Description | Common Use Case |
|-----------|-------------|-----------------|
| float32   | 32-bit floating point | Default for most networks |
| float16   | 16-bit floating point | Memory-efficient training |
| int32     | 32-bit integer | Indices, dimensions |
| int8      | 8-bit integer | Quantized networks |
| uint8     | Unsigned 8-bit integer | Image data |
| bool      | Boolean | Masks, conditions |
| qint8     | Quantized int8 | Quantized operations |
| quint8    | Quantized uint8 | Quantized operations |

Tensors handle type conversion seamlessly:

```mermaid
flowchart LR
    Tensor -- "astype()" --> NewType["New Tensor\nwith Different Type"]
    PyData["Python/NumPy Data"] -- "dtype parameter" --> TypedTensor["Tensor with\nSpecified Type"]
```

Sources: [imperative/python/megengine/tensor.py:123-129](). [imperative/python/test/unit/core/test_tensor_wrapper.py:158-176]().

## Integration with NumPy

MegEngine tensors integrate closely with NumPy:

1. Tensors can be created from NumPy arrays
2. Tensors can be converted to NumPy arrays via `.numpy()`
3. Some NumPy operations work directly with MegEngine tensors

```mermaid
flowchart TD
    NumpyArray["NumPy ndarray"] -- "Tensor(array)" --> MegTensor["MegEngine Tensor"]
    MegTensor -- ".numpy()" --> NumpyArray
    
    MegTensor -- "np.add(tensor, array)" --> MixedOp["Mixed NumPy/MegEngine Operation"]
    MixedOp --> ResultTensor["Result as MegEngine Tensor"]
```

Sources: [imperative/python/megengine/tensor.py:153-155](). [imperative/python/src/tensor.cpp:696-719](). [imperative/python/test/unit/core/test_tensor_wrapper.py:136-143]().

## Tensor and Computing Graph

Tensors can participate in both imperative execution and graph-based execution:

```mermaid
flowchart TD
    Tensor --> ImperativeExec["Imperative Execution\n(Eager Mode)"]
    Tensor --> GraphExec["Graph Execution\n(Traced/JIT Mode)"]
    
    ImperativeExec --> Direct["Direct Computation\nResults"]
    GraphExec --> VarNode["VarNode in ComputingGraph"]
    VarNode --> Optimized["Optimized Computation"]
    
    Tensor -- "detach()" --> Detached["Detached Tensor\n(No Gradient Tracking)"]
```

Sources: [imperative/python/megengine/tensor.py:157-159](). [imperative/python/src/tensor.cpp:729-732](). [imperative/python/megengine/core/tensor/megbrain_graph.py:122-164]().

## Tracing and JIT Compilation

MegEngine supports Just-In-Time (JIT) compilation of tensor operations:

```mermaid
flowchart TD
    TensorOps["Tensor Operations"] --> Tracing["@trace Decorator"]
    Tracing --> RecordedOps["Recorded Operation Sequence"]
    RecordedOps --> CompGraph["Computing Graph"]
    CompGraph --> OptimizedGraph["Optimized Graph"]
    OptimizedGraph --> Execution["Efficient Execution"]
    
    Tensor -- "mark_input_tensor()" --> TracedInput["Traced Input Tensor"]
    TracedOutput["Traced Output Tensor"] -- "mark_output_tensor()" --> Tensor
```

Sources: [imperative/python/megengine/jit/tracing.py:96-121](). [imperative/python/megengine/jit/tracing.py:282-297]().

## Serialization and Interoperability

Tensors can be serialized and shared between frameworks:

### Python Serialization

Tensors support Python's standard serialization mechanisms:

```python
# Pickle serialization
import pickle
tensor = Tensor([1, 2, 3])
serialized = pickle.dumps(tensor)
deserialized = pickle.loads(serialized)
```

### DLPack Interoperability

MegEngine supports DLPack for sharing tensors with other frameworks:

```python
# Converting to/from DLPack
dlpack = tensor.__dlpack__()
new_tensor = Tensor.from_dlpack(dlpack)
```

Sources: [imperative/python/megengine/tensor.py:226-244](). [imperative/python/megengine/tensor.py:265-279](). [imperative/python/src/tensor.cpp:795-822]().

## Parameter Class

MegEngine provides a `Parameter` class that extends `Tensor` specifically for network parameters:

```mermaid
classDiagram
    class Tensor {
        +numpy(): ndarray
        +device: string
        +dtype: dtype
        +detach()
    }
    
    class Parameter {
        // Same interface as Tensor
        // Used in Module system
    }
    
    Tensor <|-- Parameter
```

Parameters are used in the Module system and can be automatically collected for optimization.

Sources: [imperative/python/megengine/tensor.py:288-295]().

---

# Page: Module API

# Module API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dnn/include/megdnn/oprs/cv.h](dnn/include/megdnn/oprs/cv.h)
- [imperative/python/megengine/core/tensor/array_method.py](imperative/python/megengine/core/tensor/array_method.py)
- [imperative/python/megengine/core/tensor/utils.py](imperative/python/megengine/core/tensor/utils.py)
- [imperative/python/megengine/functional/elemwise.py](imperative/python/megengine/functional/elemwise.py)
- [imperative/python/megengine/functional/math.py](imperative/python/megengine/functional/math.py)
- [imperative/python/megengine/functional/nn.py](imperative/python/megengine/functional/nn.py)
- [imperative/python/megengine/functional/tensor.py](imperative/python/megengine/functional/tensor.py)
- [imperative/python/megengine/functional/vision.py](imperative/python/megengine/functional/vision.py)
- [imperative/python/megengine/module/__init__.py](imperative/python/megengine/module/__init__.py)
- [imperative/python/megengine/module/conv.py](imperative/python/megengine/module/conv.py)
- [imperative/python/megengine/module/vision.py](imperative/python/megengine/module/vision.py)
- [imperative/python/src/tensor_utils.cpp](imperative/python/src/tensor_utils.cpp)
- [imperative/python/src/tensor_utils.h](imperative/python/src/tensor_utils.h)
- [imperative/python/test/helpers/utils.py](imperative/python/test/helpers/utils.py)
- [imperative/python/test/unit/core/test_indexing_op.py](imperative/python/test/unit/core/test_indexing_op.py)
- [imperative/python/test/unit/functional/test_elemwise.py](imperative/python/test/unit/functional/test_elemwise.py)
- [imperative/python/test/unit/functional/test_functional.py](imperative/python/test/unit/functional/test_functional.py)
- [imperative/python/test/unit/functional/test_tensor.py](imperative/python/test/unit/functional/test_tensor.py)
- [imperative/python/test/unit/module/test_activation.py](imperative/python/test/unit/module/test_activation.py)
- [imperative/python/test/unit/module/test_conv.py](imperative/python/test/unit/module/test_conv.py)
- [imperative/python/test/unit/optimizer/test_lamb.py](imperative/python/test/unit/optimizer/test_lamb.py)
- [imperative/src/impl/ops/concatenate.cpp](imperative/src/impl/ops/concatenate.cpp)
- [imperative/src/impl/ops/specializations.cpp](imperative/src/impl/ops/specializations.cpp)
- [imperative/src/impl/ops/subtensor.cpp](imperative/src/impl/ops/subtensor.cpp)
- [imperative/src/impl/ops/vision.cpp](imperative/src/impl/ops/vision.cpp)
- [imperative/tablegen/generated/enum_macro.h](imperative/tablegen/generated/enum_macro.h)
- [imperative/tablegen/generated/hash.txt](imperative/tablegen/generated/hash.txt)
- [imperative/tablegen/generated/opdef.cpp.inl](imperative/tablegen/generated/opdef.cpp.inl)
- [imperative/tablegen/generated/opdef.cpy.inl](imperative/tablegen/generated/opdef.cpy.inl)
- [imperative/tablegen/generated/opdef.h.inl](imperative/tablegen/generated/opdef.h.inl)
- [imperative/tablegen/generated/opdef.py.inl](imperative/tablegen/generated/opdef.py.inl)
- [src/core/include/megbrain/ir/ops.td](src/core/include/megbrain/ir/ops.td)
- [src/custom/impl/platform/custom_cuda.cpp](src/custom/impl/platform/custom_cuda.cpp)
- [src/custom/include/megbrain/custom/platform/custom_cuda.h](src/custom/include/megbrain/custom/platform/custom_cuda.h)
- [src/opr/impl/customop/cropandpad/opr_impl.cpp](src/opr/impl/customop/cropandpad/opr_impl.cpp)
- [src/opr/impl/customop/cropandpad/opr_impl.h](src/opr/impl/customop/cropandpad/opr_impl.h)

</details>



The Module API in MegEngine provides a high-level, class-based interface for building neural network architectures. It is a layer of abstraction above the Functional API that enables easier composition of complex neural networks with parameter management.

## Purpose and Scope

This document covers the Module API, which allows developers to build neural networks by composing reusable components called "modules." The Module API handles parameter initialization, management, and computation, making it more convenient to create complex architectures compared to using the Functional API directly. For information about the lower-level tensor operations, see [Functional API](#2.1) and [Tensor System](#2.2).

## Core Concepts

The Module API is built around the core `Module` class, which serves as the base class for all neural network modules. It provides key functionality for parameter management, module composition, and computation.

### Module Class Hierarchy

```mermaid
classDiagram
    class "Module" {
        +__init__()
        +forward(inp)
        +register_forward_hook()
        +register_forward_pre_hook()
        +parameters()
        +named_parameters()
        +state_dict()
        +load_state_dict()
        +_flatten()
    }
    
    "Module" <|-- "Activation Modules"
    "Module" <|-- "Convolution Modules"
    "Module" <|-- "Normalization Modules"
    "Module" <|-- "Linear Modules"
    "Module" <|-- "Pooling Modules"
    "Module" <|-- "Container Modules"
    "Module" <|-- "RNN Modules"
    "Module" <|-- "Vision Modules"
    
    "Activation Modules" : ReLU
    "Activation Modules" : Sigmoid
    "Activation Modules" : GELU
    "Activation Modules" : Softmax
    
    "Convolution Modules" : Conv1d
    "Convolution Modules" : Conv2d
    "Convolution Modules" : Conv3d
    "Convolution Modules" : ConvTranspose2d
    
    "Normalization Modules" : BatchNorm1d
    "Normalization Modules" : BatchNorm2d
    "Normalization Modules" : LayerNorm
    "Normalization Modules" : GroupNorm
    
    "Linear Modules" : Linear
    "Linear Modules" : LinearRelu
    
    "Pooling Modules" : MaxPool2d
    "Pooling Modules" : AvgPool2d
    "Pooling Modules" : AdaptiveMaxPool2d
    
    "Container Modules" : Sequential
    "Container Modules" : Concat
    
    "RNN Modules" : RNN
    "RNN Modules" : LSTM
    "RNN Modules" : RNNCell
    
    "Vision Modules" : Resize
    "Vision Modules" : Rotate
    "Vision Modules" : GaussianBlur
```

Sources: [imperative/python/megengine/module/__init__.py:1-61](). This diagram shows the main categories of modules available in MegEngine's Module API.

### Module-Function Relationship

```mermaid
flowchart TD
    subgraph "Module API"
        Module["`**Module**
        - Encapsulates parameters
        - Defines network structure`"]
        Conv2d["`**Conv2d**
        - Weights & biases
        - Configuration parameters`"]
        ReLU["`**ReLU**
        - No parameters
        - Simple activation`"]
    end
    
    subgraph "Functional API"
        Functional["`**Functional API**
        - Low-level operations
        - Works directly with tensors`"]
        conv2d_func["`**F.conv2d()**
        - Core convolution operation`"]
        relu_func["`**F.relu()**
        - Core ReLU operation`"]
    end
    
    Module --> Conv2d
    Module --> ReLU
    
    Conv2d -- "forward() calls" --> conv2d_func
    ReLU -- "forward() calls" --> relu_func
    
    conv2d_func --> Functional
    relu_func --> Functional
```

Sources: [imperative/python/megengine/module/conv.py:1-611](). This diagram illustrates the relationship between Module API classes and their corresponding functions in the Functional API.

## Basic Usage

### Creating and Using Modules

To use the Module API, you create instances of module classes and compose them to build your neural network:

```python
import megengine.module as M
import megengine.functional as F

# Create a simple neural network
class SimpleNet(M.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = M.Conv2d(3, 64, kernel_size=3, padding=1)
        self.bn1 = M.BatchNorm2d(64)
        self.conv2 = M.Conv2d(64, 128, kernel_size=3, padding=1)
        self.bn2 = M.BatchNorm2d(128)
        self.fc = M.Linear(128 * 8 * 8, 10)
        
    def forward(self, x):
        x = self.conv1(x)
        x = F.relu(self.bn1(x))
        x = F.max_pool2d(x, 2)
        x = self.conv2(x)
        x = F.relu(self.bn2(x))
        x = F.max_pool2d(x, 2)
        x = F.flatten(x, 1)
        x = self.fc(x)
        return x

# Create an instance of the network
model = SimpleNet()
```

Sources: [imperative/python/megengine/module/__init__.py:1-61](), [imperative/python/megengine/module/conv.py:1-611]().

### Module Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Module as Module Class
    participant Parameters as Module Parameters
    participant Functional as Functional API
    
    User->>Module: Create module
    Module->>Parameters: Initialize parameters
    Note over Parameters: Weights and biases created with random initial values
    
    User->>Module: forward(input)
    Module->>Functional: Call functional API operations
    Functional-->>Module: Return computed output
    Module-->>User: Return output
    
    User->>Module: state_dict()
    Module-->>User: Return parameter dictionary
    
    User->>Module: load_state_dict(state_dict)
    Module->>Parameters: Update parameters with loaded values
```

Sources: [imperative/python/megengine/module/conv.py:24-69]().

## Key Module Categories

The Module API provides various categories of neural network building blocks:

### Convolution Modules

These modules implement different types of convolution operations:

| Module | Description |
|--------|-------------|
| `Conv1d` | 1D convolution layer |
| `Conv2d` | 2D convolution layer |
| `Conv3d` | 3D convolution layer |
| `ConvTranspose2d` | 2D transposed convolution layer |
| `DeformableConv2d` | Deformable convolution layer |
| `LocalConv2d` | Local convolution layer with untied weights |

Sources: [imperative/python/megengine/module/conv.py:1-611]().

### Activation Modules

These modules implement non-linear activation functions:

| Module | Description |
|--------|-------------|
| `ReLU` | Rectified Linear Unit activation |
| `LeakyReLU` | Leaky version of ReLU |
| `PReLU` | Parametric ReLU with learnable slope |
| `GELU` | Gaussian Error Linear Unit |
| `Sigmoid` | Sigmoid activation |
| `SiLU` | Sigmoid Linear Unit (Swish) |
| `Softmax` | Softmax activation |

Sources: [imperative/python/megengine/module/__init__.py:3]().

### Normalization Modules

These modules implement different normalization techniques:

| Module | Description |
|--------|-------------|
| `BatchNorm1d` | Batch normalization for 1D inputs |
| `BatchNorm2d` | Batch normalization for 2D inputs |
| `SyncBatchNorm` | Synchronized batch normalization for distributed training |
| `LayerNorm` | Layer normalization |
| `GroupNorm` | Group normalization |
| `InstanceNorm` | Instance normalization |

Sources: [imperative/python/megengine/module/__init__.py:6-32]().

### Linear and Pooling Modules

| Module | Description |
|--------|-------------|
| `Linear` | Fully connected layer |
| `MaxPool2d` | 2D max pooling |
| `AvgPool2d` | 2D average pooling |
| `AdaptiveMaxPool2d` | 2D adaptive max pooling |
| `AdaptiveAvgPool2d` | 2D adaptive average pooling |

Sources: [imperative/python/megengine/module/__init__.py:4-35]().

### Container Modules

These modules help organize and compose other modules:

| Module | Description |
|--------|-------------|
| `Sequential` | Container that runs modules in sequence |
| `Concat` | Container that concatenates outputs from multiple modules |

Sources: [imperative/python/megengine/module/__init__.py:7-38]().

## Implementation Details

### Parameter Management

The `Module` base class manages parameters (weights and biases) as `Parameter` objects, which are special tensors that require gradients for optimization. Parameters are automatically registered when assigned as instance attributes.

```python
# From the Conv2d implementation
self.weight = Parameter(np.zeros(self._infer_weight_shape(), dtype=np.float32))
self.bias = None
if bias:
    self.bias = Parameter(np.zeros(self._infer_bias_shape(), dtype=np.float32))
```

Sources: [imperative/python/megengine/module/conv.py:44-58]().

### Forward Method Implementation

Each module implements a `forward` method that defines the computation flow. This method typically uses functions from the Functional API to perform the actual operations:

```python
# From the Conv2d implementation
def forward(self, inp):
    return conv2d(
        inp,
        self.weight,
        self.bias,
        self.stride,
        self.padding,
        self.dilation,
        self.groups,
        conv_mode=self.conv_mode,
        compute_mode=self.compute_mode,
    )
```

Sources: [imperative/python/megengine/module/conv.py:132-143]().

### Parameter Initialization

Modules provide initialization methods for parameters. For instance, the `_ConvNd` base class:

```python
def reset_parameters(self) -> None:
    fanin = self._get_fanin()
    std = np.sqrt(1 / fanin)
    init.normal_(self.weight, 0.0, std)
    if self.bias is not None:
        init.zeros_(self.bias)
```

Sources: [imperative/python/megengine/module/conv.py:64-69]().

## Creating Custom Modules

You can create custom modules by subclassing the `Module` base class:

```python
import megengine.module as M
import megengine.functional as F

class CustomModule(M.Module):
    def __init__(self, in_features, out_features):
        super().__init__()
        self.linear1 = M.Linear(in_features, 128)
        self.linear2 = M.Linear(128, out_features)
        
    def forward(self, x):
        x = F.relu(self.linear1(x))
        x = self.linear2(x)
        return x
```

A custom module should:
1. Inherit from `M.Module`
2. Initialize parameters and sub-modules in `__init__`
3. Define the forward computation in the `forward` method

Sources: [imperative/python/megengine/module/__init__.py:30]().

## Module API in the MegEngine Architecture

```mermaid
flowchart TD
    subgraph "Python Frontend"
        ModuleAPI["`**Module API** (2.3)
        High-level, class-based interface
        For building neural networks`"]
        FunctionalAPI["`**Functional API** (2.1)
        Function-based tensor operations`"]
        TensorSystem["`**Tensor System** (2.2)
        Base data structure`"]
    end
    
    subgraph "Core Implementation"
        Interpreter["`**Interpreter**
        Executes operations`"]
        ComputingGraph["`**Computing Graph**
        Represents computation`"]
    end
    
    ModuleAPI -->|"uses"| FunctionalAPI
    FunctionalAPI -->|"operates on"| TensorSystem
    TensorSystem -->|"executed by"| Interpreter
    Interpreter -->|"builds"| ComputingGraph
```

Sources: [imperative/python/megengine/module/__init__.py:1-61](), [imperative/python/megengine/functional/nn.py:1-1152](), [imperative/python/test/unit/module/test_conv.py:1-16]().

## Performance Considerations

### Module Reuse

Modules are designed to be reusable components. When the same module is applied to different inputs, it reuses the same parameters, which is memory-efficient:

```python
# Create one convolution module
conv = M.Conv2d(64, 128, kernel_size=3)

# Apply it to different inputs - uses the same weights
output1 = conv(input1)
output2 = conv(input2)
```

### JIT Tracing

Modules can be used with MegEngine's JIT (Just-In-Time) tracing system to optimize execution speed:

```python
import megengine.jit as jit

@jit.trace
def predict(model, data):
    return model(data)
```

## Conclusion

The Module API is a foundational component of MegEngine that simplifies building neural networks by providing reusable building blocks with automatic parameter management. It follows a class-based design pattern where each module encapsulates parameters and defines its computation through a forward method, which typically leverages the Functional API for actual operations.

By composing modules, you can create complex neural network architectures with clean, organized code. The API balances high-level abstractions for usability with access to low-level operations for flexibility.

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/dtr/dtr.py](imperative/python/megengine/dtr/dtr.py)
- [imperative/python/megengine/utils/profiler.py](imperative/python/megengine/utils/profiler.py)
- [imperative/python/test/integration/test_dtr.py](imperative/python/test/integration/test_dtr.py)
- [imperative/python/test/integration/test_grad_detach.py](imperative/python/test/integration/test_grad_detach.py)
- [imperative/python/test/unit/core/test_interpreter.py](imperative/python/test/unit/core/test_interpreter.py)
- [imperative/src/impl/interpreter/commands.h](imperative/src/impl/interpreter/commands.h)
- [imperative/src/impl/interpreter/interpreter_impl.cpp](imperative/src/impl/interpreter/interpreter_impl.cpp)
- [imperative/src/impl/interpreter/interpreter_impl.h](imperative/src/impl/interpreter/interpreter_impl.h)
- [imperative/src/impl/interpreter/option_manager.h](imperative/src/impl/interpreter/option_manager.h)
- [imperative/src/impl/interpreter/tensor_info.h](imperative/src/impl/interpreter/tensor_info.h)
- [imperative/src/impl/profiler.cpp](imperative/src/impl/profiler.cpp)
- [imperative/src/impl/profiler/chrome_timeline.cpp](imperative/src/impl/profiler/chrome_timeline.cpp)
- [imperative/src/impl/profiler/events.h](imperative/src/impl/profiler/events.h)
- [imperative/src/impl/profiler/formats.h](imperative/src/impl/profiler/formats.h)
- [imperative/src/impl/profiler/memory_chunk.cpp](imperative/src/impl/profiler/memory_chunk.cpp)
- [imperative/src/impl/profiler/states.h](imperative/src/impl/profiler/states.h)
- [imperative/src/include/megbrain/imperative/interpreter.h](imperative/src/include/megbrain/imperative/interpreter.h)
- [imperative/src/include/megbrain/imperative/profiler.h](imperative/src/include/megbrain/imperative/profiler.h)
- [imperative/src/include/megbrain/imperative/utils/to_string.h](imperative/src/include/megbrain/imperative/utils/to_string.h)
- [src/core/impl/graph/bases.cpp](src/core/impl/graph/bases.cpp)
- [src/core/impl/graph/cg_impl.cpp](src/core/impl/graph/cg_impl.cpp)
- [src/core/impl/graph/cg_impl.h](src/core/impl/graph/cg_impl.h)
- [src/core/impl/graph/eager_eval.cpp](src/core/impl/graph/eager_eval.cpp)
- [src/core/impl/graph/grad_manager.cpp](src/core/impl/graph/grad_manager.cpp)
- [src/core/impl/graph/operator_node.cpp](src/core/impl/graph/operator_node.cpp)
- [src/core/impl/graph/seq_comp_node_opt_impl.cpp](src/core/impl/graph/seq_comp_node_opt_impl.cpp)
- [src/core/impl/graph/seq_comp_node_opt_impl.h](src/core/impl/graph/seq_comp_node_opt_impl.h)
- [src/core/impl/graph/static_infer_impl.cpp](src/core/impl/graph/static_infer_impl.cpp)
- [src/core/impl/graph/static_infer_impl.h](src/core/impl/graph/static_infer_impl.h)
- [src/core/impl/graph/symbol_var.cpp](src/core/impl/graph/symbol_var.cpp)
- [src/core/impl/graph/topo_sort.cpp](src/core/impl/graph/topo_sort.cpp)
- [src/core/impl/graph/var_node.cpp](src/core/impl/graph/var_node.cpp)
- [src/core/impl/graph/var_node_mem_mgr.cpp](src/core/impl/graph/var_node_mem_mgr.cpp)
- [src/core/impl/graph/var_node_mem_mgr.h](src/core/impl/graph/var_node_mem_mgr.h)
- [src/core/impl/graph/var_node_mem_mgr/defrag.cpp](src/core/impl/graph/var_node_mem_mgr/defrag.cpp)
- [src/core/include/megbrain/graph/cg.h](src/core/include/megbrain/graph/cg.h)
- [src/core/include/megbrain/graph/operator_node.h](src/core/include/megbrain/graph/operator_node.h)
- [src/core/include/megbrain/graph/seq_comp_node_opt.h](src/core/include/megbrain/graph/seq_comp_node_opt.h)
- [src/core/include/megbrain/graph/var_node.h](src/core/include/megbrain/graph/var_node.h)
- [src/core/include/megbrain/utils/mempool.h](src/core/include/megbrain/utils/mempool.h)
- [src/core/test/graph/misc.cpp](src/core/test/graph/misc.cpp)

</details>



This document explains the Runtime System of MegEngine, which is responsible for executing operations on tensors, managing memory, and handling asynchronous execution in both imperative and graph-based modes. The runtime system serves as the execution engine that powers computation in MegEngine.

For information about the Tensor System itself, see [Tensor System](#2.2). For details about the Computing Graph System used for static graph execution, see [Computing Graph System](#3.3).

## Architecture Overview

The MegEngine Runtime System is built around an interpreter-based execution model that supports both imperative execution (eager mode) and graph-based execution. The core components include:

```mermaid
flowchart TD
    classDef coreClass fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef compClass fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef memClass fill:#f9f9f9,stroke:#333,stroke-width:1px;

    User["User Code"]
    Interpreter["Interpreter\n(Central Execution Controller)"]:::coreClass
    Channel["Channel\n(Command Interface)"]:::coreClass
    CommandProc["Command Processor\n(Worker Thread)"]:::coreClass
    MemMgr["Memory Management\n(Allocation & DTR)"]:::memClass
    DevExec["Device Execution\n(CPU/GPU)"]:::compClass
    Profiler["Profiler\n(Performance Monitoring)"]:::coreClass

    User --> Channel
    Channel --> Interpreter
    Interpreter --> CommandProc
    CommandProc --> MemMgr
    CommandProc --> DevExec
    Interpreter <-.-> Profiler
    
    subgraph "Runtime System"
        Interpreter
        Channel
        CommandProc
        MemMgr
        DevExec
        Profiler
    end
```

Sources:
- [imperative/src/include/megbrain/imperative/interpreter.h:1-85](imperative/src/include/megbrain/imperative/interpreter.h:1-85)
- [imperative/src/impl/interpreter/interpreter_impl.h:1-318](imperative/src/impl/interpreter/interpreter_impl.h:1-318)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:1-1044](imperative/src/impl/interpreter/interpreter_impl.cpp:1-1044)

## Interpreter and Channel System

The core of MegEngine's runtime system is the `Interpreter` and its `Channel` interface. The Interpreter manages execution of operations, while Channels provide a communication mechanism between user code and the execution engine.

### Interpreter and Channel Interface

The Interpreter provides an interface for creating execution channels:

```mermaid
classDiagram
    class Interpreter {
        +create_channel(): Channel*
        +inst(): Interpreter&
    }
    
    class Channel {
        +put(HostTensorND, bool): Handle
        +put(DeviceTensorND, HostTensorND): Handle
        +del(Handle): void
        +drop(Handle): void
        +apply_op(OpDef, Handles): SmallVector~Handle~
        +get_value(Handle): HostTensorND
        +get_shape(Handle): TensorShape
        +get_dtype(Handle): DType
        +get_device(Handle): CompNode
        +get_dev_tensor(Handle): DeviceTensorND
        +sync(): void
        +close(): void
        +set_option(string, size_t): void
    }
    
    Interpreter --> Channel : creates
```

Sources:
- [imperative/src/include/megbrain/imperative/interpreter.h:24-83](imperative/src/include/megbrain/imperative/interpreter.h:24-83)
- [imperative/src/impl/interpreter/interpreter_impl.h:36-317](imperative/src/impl/interpreter/interpreter_impl.h:36-317)

### Command Execution Model

The Channel operates using a command-based execution model. Operations are wrapped as commands and pushed to a command queue for execution by a worker thread:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Channel as "ChannelImpl"
    participant Queue as "WorkQueue"
    participant Worker as "Worker Thread"
    participant Memory as "Memory Manager"
    participant Device as "Device Execution"
    
    User->>Channel: apply_op(OpDef, inputs)
    Channel->>Channel: create ApplyOp command
    Channel->>Queue: add_task(Command)
    Queue-->>Worker: notify
    Worker->>Worker: process_one_task(Command)
    Worker->>Memory: allocate tensor memory
    Worker->>Device: execute operation
    Worker->>Memory: update tensor info
    Worker-->>Channel: finish processing
    Channel-->>User: return output handles
```

Sources:
- [imperative/src/impl/interpreter/commands.h:1-206](imperative/src/impl/interpreter/commands.h:1-206)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:430-485](imperative/src/impl/interpreter/interpreter_impl.cpp:430-485)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:794-934](imperative/src/impl/interpreter/interpreter_impl.cpp:794-934)

## Execution Flow

The execution flow in MegEngine's runtime system follows a specific path from the user's operation request to device execution and result retrieval.

### Operation Execution Process

When an operation is requested through the `apply_op` method, it goes through several stages of processing:

```mermaid
flowchart TD
    Start["User calls apply_op"] --> Lock["Acquire mutex lock"]
    Lock --> ValidateInputs["Validate input handles"]
    ValidateInputs --> CollectInputs["Collect input tensors and descriptors"]
    CollectInputs --> InferOutputs["Infer output tensor shapes"]
    InferOutputs --> CreateOutputs["Create output tensors"]
    CreateOutputs --> DispatchMode["Choose dispatch mode\n(DEFAULT_CPU or KERNEL)"]
    
    DispatchMode -->|DEFAULT_CPU| HostExec["Execute on CPU with host data"]
    DispatchMode -->|KERNEL| KernelExec["Execute on device with kernel"]
    
    HostExec --> ReturnResult["Return output handles"]
    KernelExec --> ReturnResult
    
    ReturnResult --> SyncCheck["Check if sync needed\n(based on async_level)"]
    SyncCheck -->|async_level=0| SyncAndCheck["Sync and check for errors"]
    SyncCheck -->|async_level>0| EndAsync["Return immediately"]
    
    SyncAndCheck --> End["End"]
    EndAsync --> End
```

Sources:
- [imperative/src/impl/interpreter/interpreter_impl.cpp:430-485](imperative/src/impl/interpreter/interpreter_impl.cpp:430-485)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:352-428](imperative/src/impl/interpreter/interpreter_impl.cpp:352-428)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:256-351](imperative/src/impl/interpreter/interpreter_impl.cpp:256-351)

### Tensor Lifecycle Management

Each tensor in the runtime system is represented by a `TensorInfo` object that tracks its state and properties:

```mermaid
stateDiagram-v2
    [*] --> Allocated: Channel::put()
    Allocated --> Produced: Compute completed
    Produced --> Dropped: Channel::drop()
    Dropped --> Produced: Regenerated
    Produced --> [*]: Channel::del()
    Dropped --> [*]: Channel::del()
```

Sources:
- [imperative/src/impl/interpreter/tensor_info.h:1-238](imperative/src/impl/interpreter/tensor_info.h:1-238)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:137-206](imperative/src/impl/interpreter/interpreter_impl.cpp:137-206)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:627-769](imperative/src/impl/interpreter/interpreter_impl.cpp:627-769)

## Asynchronous Execution Levels

MegEngine's Runtime System supports different levels of asynchronous execution, controlled by the `async_level` option. This determines how errors are propagated and when operations are synchronized.

| Async Level | Error Handling | Synchronization | Use Case |
|-------------|----------------|-----------------|----------|
| 0 | Both device and user errors are synchronous | Synchronizes after each operation | Debugging and step-by-step execution |
| 1 | User errors are synchronous, device errors are asynchronous | Synchronizes for shape inference errors | Balance between responsiveness and user error detection |
| 2 | Both device and user errors are asynchronous | No synchronization until explicitly requested | Maximum performance for production |

Sources:
- [imperative/src/impl/interpreter/option_manager.h:14-71](imperative/src/impl/interpreter/option_manager.h:14-71)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:164-177](imperative/src/impl/interpreter/interpreter_impl.cpp:164-177)
- [imperative/python/test/unit/core/test_interpreter.py:13-41](imperative/python/test/unit/core/test_interpreter.py:13-41)

## Memory Management and DTR

One of the key features of MegEngine's Runtime System is its sophisticated memory management, including the Dynamic Tensor Release (DTR) system that helps optimize memory usage during execution.

### Memory Allocation Strategies

The runtime system uses different memory allocation strategies depending on the context:

```mermaid
flowchart TD
    TensorCreation["Tensor Creation"] --> CheckFlags["Check tensor flags"]
    CheckFlags -->|RT_FORCE_DYNAMIC_MEM_ALLOC| DynamicAlloc["Dynamic Memory Allocation"]
    CheckFlags -->|NO_SYS_STATIC_MEM_ALLOC| DynamicAlloc
    CheckFlags -->|Default| StaticAlloc["Static Memory Allocation"]
    
    DynamicAlloc --> AllocCheck["Check if allocation succeeds"]
    StaticAlloc --> AllocCheck
    
    AllocCheck -->|Success| Return["Return allocated tensor"]
    AllocCheck -->|Failure with enable_var_mem_defragment| Defragment["Perform memory defragmentation"]
    Defragment --> RetryAlloc["Retry allocation"]
    
    RetryAlloc -->|Success| Return
    RetryAlloc -->|Failure| ThrowError["Throw MemAllocError"]
```

Sources:
- [src/core/impl/graph/var_node_mem_mgr.cpp:1-620](src/core/impl/graph/var_node_mem_mgr.cpp:1-620)
- [src/core/impl/graph/var_node_mem_mgr.h:1-100](src/core/impl/graph/var_node_mem_mgr.h:1-100)

### Dynamic Tensor Release (DTR)

The DTR system optimizes memory usage by automatically releasing tensor memory that is not currently needed and regenerating it when required:

```mermaid
flowchart TD
    Start["Execute operation"] --> MemCheck["Check memory usage"]
    MemCheck -->|Below threshold| Continue["Continue execution"]
    MemCheck -->|Above threshold| FindCandidate["Find best eviction candidate"]
    
    FindCandidate --> EvalTensors["Evaluate tensors based on:\n- Size\n- Recomputation cost\n- Time since last use"]
    EvalTensors --> EvictTensor["Evict tensor by dropping"]
    EvictTensor --> UpdateDSU["Update disjoint-set union tracking"]
    
    UpdateDSU --> ReCheck["Re-check memory usage"]
    ReCheck -->|Still above threshold| FindCandidate
    ReCheck -->|Below threshold| Continue
    
    Continue --> TensorUse["Need to use a tensor"]
    TensorUse --> CheckEvicted["Check if tensor was evicted"]
    CheckEvicted -->|Not evicted| UseDirectly["Use tensor directly"]
    CheckEvicted -->|Evicted| Regenerate["Regenerate tensor by\nre-executing producer op"]
    
    Regenerate --> UseDirectly
```

Sources:
- [imperative/src/impl/interpreter/interpreter_impl.h:197-310](imperative/src/impl/interpreter/interpreter_impl.h:197-310)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:622-685](imperative/src/impl/interpreter/interpreter_impl.cpp:622-685)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:772-810](imperative/src/impl/interpreter/interpreter_impl.cpp:772-810)
- [imperative/python/test/integration/test_dtr.py:93-166](imperative/python/test/integration/test_dtr.py:93-166)

## Profiling and Performance Monitoring

The Runtime System includes a comprehensive profiling subsystem that allows developers to analyze execution performance, memory usage, and operation flow.

### Profiler Architecture

The profiler system records events throughout the execution process and can generate various visualizations of the collected data:

```mermaid
flowchart TD
    API["Python API\nProfiler class"] --> StartProfile["start_profile()"]
    API --> StopProfile["stop_profile()"]
    
    StartProfile --> RecordEvents["Record profile events"]
    RecordEvents --> OpDispatch["Operation dispatch"]
    RecordEvents --> KernelLaunch["Kernel launch"]
    RecordEvents --> TensorCreate["Tensor creation"]
    RecordEvents --> TensorRelease["Tensor release"]
    
    StopProfile --> CollectData["Collect profile data"]
    CollectData --> ChromeTimeline["Chrome Timeline format"]
    CollectData --> MemoryFlow["Memory flow visualization"]
    
    ChromeTimeline --> FileOutput["Write to file"]
    MemoryFlow --> FileOutput
```

Sources:
- [imperative/src/include/megbrain/imperative/profiler.h:1-219](imperative/src/include/megbrain/imperative/profiler.h:1-219)
- [imperative/src/impl/profiler.cpp:1-87](imperative/src/impl/profiler.cpp:1-87)
- [imperative/src/impl/profiler/chrome_timeline.cpp:1-400](imperative/src/impl/profiler/chrome_timeline.cpp:1-400)
- [imperative/python/megengine/utils/profiler.py:1-100](imperative/python/megengine/utils/profiler.py:1-100)

### Event System

The profiler tracks various events during execution to provide a comprehensive view of the runtime system's behavior:

| Event Type | Description | Information Captured |
|------------|-------------|----------------------|
| OpDispatch | Operation dispatch to execution engine | Operation name, parameters, inputs, outputs |
| OpExecute | Actual execution of an operation | Execution time, device |
| KernelLaunch | Launch of device kernel | Device, kernel parameters |
| TensorProduce | Tensor creation | Size, shape, data type, device |
| TensorRelease | Tensor memory release | Tensor ID, lifetime |
| TensorGetProp | Property access for tensor | Property type (shape, dtype, etc.) |
| ScopeEvent | Execution scope tracking | Scope name, nesting level |

Sources:
- [imperative/src/impl/profiler/events.h:1-350](imperative/src/impl/profiler/events.h:1-350)
- [imperative/src/impl/profiler/states.h:1-100](imperative/src/impl/profiler/states.h:1-100)

## Integration with Computing Graph

While this document focuses on the Runtime System, it's important to understand how it integrates with the Computing Graph system for static graph execution.

### Bridging Imperative and Graph Execution

MegEngine supports both imperative execution (via the Interpreter) and graph-based execution (via ComputingGraph):

```mermaid
flowchart LR
    User["User Code"] --> ImperativeMode["Imperative Mode\n(Interpreter)"]
    User --> GraphMode["Graph Mode\n(ComputingGraph)"]
    
    ImperativeMode --> InterpreterChannel["Interpreter Channel"]
    InterpreterChannel --> CommandExecution["Command Execution"]
    
    GraphMode --> CompileGraph["Compile Graph"]
    CompileGraph --> AsyncExecutable["AsyncExecutable"]
    AsyncExecutable --> GraphExecution["Graph Execution"]
    
    CommandExecution --> DeviceExecution["Device Execution\n(CPU/GPU/etc.)"]
    GraphExecution --> DeviceExecution
    
    subgraph "Runtime System"
        InterpreterChannel
        CommandExecution
        CompileGraph
        AsyncExecutable
        GraphExecution
        DeviceExecution
    end
```

Sources:
- [src/core/include/megbrain/graph/cg.h:166-664](src/core/include/megbrain/graph/cg.h:166-664)
- [src/core/impl/graph/cg_impl.cpp:1-200](src/core/impl/graph/cg_impl.cpp:1-200)

### Computing Graph and AsyncExecutable

The ComputingGraph system compiles a graph of operations into an AsyncExecutable that can be executed by the runtime system:

1. Graph Construction: Users build a graph by adding operators and tensors
2. Compilation: The graph is compiled into an executable form
3. Execution: The AsyncExecutable runs the compiled graph
4. Memory Management: The same memory management strategies (including DTR) can be applied to graph execution

The AsyncExecutable interfaces with the same underlying execution and memory management systems as the imperative mode, providing a unified runtime environment.

Sources:
- [src/core/include/megbrain/graph/cg.h:166-230](src/core/include/megbrain/graph/cg.h:166-230)
- [src/core/impl/graph/cg_impl.cpp:430-708](src/core/impl/graph/cg_impl.cpp:430-708)

---

# Page: Interpreter and Execution Engine

# Interpreter and Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/dtr/dtr.py](imperative/python/megengine/dtr/dtr.py)
- [imperative/python/megengine/utils/profiler.py](imperative/python/megengine/utils/profiler.py)
- [imperative/python/src/helper.h](imperative/python/src/helper.h)
- [imperative/python/src/imperative_rt.cpp](imperative/python/src/imperative_rt.cpp)
- [imperative/python/src/numpy_dtypes.cpp](imperative/python/src/numpy_dtypes.cpp)
- [imperative/python/src/numpy_dtypes.h](imperative/python/src/numpy_dtypes.h)
- [imperative/python/test/integration/test_dtr.py](imperative/python/test/integration/test_dtr.py)
- [imperative/python/test/integration/test_grad_detach.py](imperative/python/test/integration/test_grad_detach.py)
- [imperative/python/test/unit/core/test_interpreter.py](imperative/python/test/unit/core/test_interpreter.py)
- [imperative/src/impl/interpreter/commands.h](imperative/src/impl/interpreter/commands.h)
- [imperative/src/impl/interpreter/interpreter_impl.cpp](imperative/src/impl/interpreter/interpreter_impl.cpp)
- [imperative/src/impl/interpreter/interpreter_impl.h](imperative/src/impl/interpreter/interpreter_impl.h)
- [imperative/src/impl/interpreter/option_manager.h](imperative/src/impl/interpreter/option_manager.h)
- [imperative/src/impl/interpreter/tensor_info.h](imperative/src/impl/interpreter/tensor_info.h)
- [imperative/src/impl/op_def.cpp](imperative/src/impl/op_def.cpp)
- [imperative/src/impl/op_trait.cpp](imperative/src/impl/op_trait.cpp)
- [imperative/src/impl/op_trait.h](imperative/src/impl/op_trait.h)
- [imperative/src/impl/ops/batch_norm.cpp](imperative/src/impl/ops/batch_norm.cpp)
- [imperative/src/impl/ops/broadcast.cpp](imperative/src/impl/ops/broadcast.cpp)
- [imperative/src/impl/ops/cond_take.cpp](imperative/src/impl/ops/cond_take.cpp)
- [imperative/src/impl/ops/elemwise.cpp](imperative/src/impl/ops/elemwise.cpp)
- [imperative/src/impl/ops/reduce.cpp](imperative/src/impl/ops/reduce.cpp)
- [imperative/src/impl/ops/tensor_manip.cpp](imperative/src/impl/ops/tensor_manip.cpp)
- [imperative/src/impl/physical_tensor.cpp](imperative/src/impl/physical_tensor.cpp)
- [imperative/src/impl/profiler.cpp](imperative/src/impl/profiler.cpp)
- [imperative/src/impl/profiler/chrome_timeline.cpp](imperative/src/impl/profiler/chrome_timeline.cpp)
- [imperative/src/impl/profiler/events.h](imperative/src/impl/profiler/events.h)
- [imperative/src/impl/profiler/formats.h](imperative/src/impl/profiler/formats.h)
- [imperative/src/impl/profiler/memory_chunk.cpp](imperative/src/impl/profiler/memory_chunk.cpp)
- [imperative/src/impl/profiler/states.h](imperative/src/impl/profiler/states.h)
- [imperative/src/impl/proxy_graph.cpp](imperative/src/impl/proxy_graph.cpp)
- [imperative/src/impl/proxy_graph.h](imperative/src/impl/proxy_graph.h)
- [imperative/src/impl/proxy_graph_detail.cpp](imperative/src/impl/proxy_graph_detail.cpp)
- [imperative/src/include/megbrain/imperative/interpreter.h](imperative/src/include/megbrain/imperative/interpreter.h)
- [imperative/src/include/megbrain/imperative/op_def.h](imperative/src/include/megbrain/imperative/op_def.h)
- [imperative/src/include/megbrain/imperative/physical_tensor.h](imperative/src/include/megbrain/imperative/physical_tensor.h)
- [imperative/src/include/megbrain/imperative/profiler.h](imperative/src/include/megbrain/imperative/profiler.h)
- [imperative/src/include/megbrain/imperative/proxy_graph_detail.h](imperative/src/include/megbrain/imperative/proxy_graph_detail.h)
- [imperative/src/include/megbrain/imperative/utils/to_string.h](imperative/src/include/megbrain/imperative/utils/to_string.h)

</details>



The Interpreter and Execution Engine is the core runtime system in MegEngine that executes tensor operations in an imperative manner. It sits between the Python API and the underlying computation backends (like CPU, CUDA), translating high-level operations into device-specific computations. This page explains how the system works, its architecture, and key features like asynchronous execution and memory management. For information about the tensor representation system, see [Tensor System](#2.2), and for memory management specifics, see [Dynamic Tensor Release (DTR)](#3.2).

## Architecture Overview

The Interpreter and Execution Engine follows a command-based architecture where operations are encoded as commands and executed by worker threads. The system is designed to support both synchronous and asynchronous execution modes.

```mermaid
flowchart TD
    classDef core fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef execution fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef tensor fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    Python["Python API"] --> ImperativeRT["imperative_rt"]
    
    subgraph CoreComponents["Core Components"]
        direction TB
        ImperativeRT --> Interpreter["Interpreter"]:::core
        Interpreter --> Channel["Channel"]:::core
        Channel --> CommandQueue["Command Queue"]:::core
        CommandQueue --> WorkerThread["Worker Thread"]:::core
    end
    
    subgraph Execution["Execution Components"]
        direction TB
        WorkerThread --> Commands["Commands\n(Put, ApplyOp, Del, etc.)"]:::execution
        Commands --> Dispatchers["Dispatchers\n(DEFAULT_CPU, KERNEL)"]:::execution
        Dispatchers --> OpTraits["Operation Traits"]:::execution
    end
    
    subgraph TensorManagement["Tensor Management"]
        direction TB
        Channel --> TensorInfo["TensorInfo"]:::tensor
        TensorInfo --> PhysicalTensor["Physical Tensor"]:::tensor
        PhysicalTensor --> DeviceTensor["Device Tensor"]:::tensor
        PhysicalTensor --> HostTensor["Host Tensor"]:::tensor
    end
    
    Dispatchers --> Backend["Backend Execution\n(MegDNN, CompNode)"]
```

Sources: [imperative/src/include/megbrain/imperative/interpreter.h](), [imperative/src/impl/interpreter/interpreter_impl.h](), [imperative/src/impl/interpreter/interpreter_impl.cpp]()

### Key Components

1. **Interpreter**: The main interface for the execution system, responsible for creating execution channels.

2. **Channel**: The conduit for executing operations, providing methods for tensor operations like `put`, `apply_op`, `get_value`, etc.

3. **Command Queue**: A queue system that handles commands asynchronously in a worker thread.

4. **TensorInfo**: A structure that maintains metadata about tensors, including shape, dtype, device, as well as execution and eviction information.

5. **OpDef and OpTraits**: Define operations and their behaviors, including execution, shape inference, and memory management policies.

Sources: [imperative/src/include/megbrain/imperative/interpreter.h:25-81](), [imperative/src/impl/interpreter/interpreter_impl.h:36-317](), [imperative/src/include/megbrain/imperative/op_def.h:18-102]()

## Command System

The Interpreter works through a command-based execution model. Operations are encoded as commands and executed by a worker thread.

```mermaid
flowchart LR
    classDef commandClass fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    API["Python API"] --> |"Creates Commands"| Channel["ChannelImpl"]
    
    subgraph CommandSystem["Command System"]
        direction TB
        Channel --> |"Enqueues"| WorkerQueue["WorkQueue"]:::commandClass
        WorkerQueue --> |"Processes"| Worker["Worker Thread"]:::commandClass
        
        subgraph Commands["Commands"]
            direction TB
            Put["Put\n(Add tensor)"]:::commandClass
            ApplyOp["ApplyOp\n(Execute operation)"]:::commandClass
            Del["Del\n(Delete tensor)"]:::commandClass
            Drop["Drop\n(Mark for eviction)"]:::commandClass
            GetValue["GetValue\n(Retrieve data)"]:::commandClass
            SetOption["SetOption\n(Configure behavior)"]:::commandClass
        end
        
        Worker --> |"Executes"| Commands
    end
    
    Commands --> |"Affects"| Tensors["Tensor Pool"]
    Commands --> |"Modifies"| Options["Channel Options"]
    Commands --> |"Executes on"| Devices["Compute Devices"]
```

Sources: [imperative/src/impl/interpreter/commands.h](), [imperative/src/impl/interpreter/interpreter_impl.cpp:88-219]()

### Command Types

The Interpreter supports several command types:

| Command | Description |
|---------|-------------|
| `Put` | Adds a tensor to the system |
| `ApplyOp` | Executes an operation on tensors |
| `Del` | Deletes a tensor |
| `Drop` | Marks a tensor for potential eviction |
| `GetValue` | Retrieves tensor values |
| `SetOption` | Configures runtime behavior |

Each command is enqueued in the command queue and executed by the worker thread. The worker thread processes commands in the order they are received.

Sources: [imperative/src/impl/interpreter/commands.h:22-169](), [imperative/src/impl/interpreter/interpreter_impl.cpp:132-602]()

## Execution Flow

The execution flow in the Interpreter system involves several stages, from receiving operations to executing them on devices.

```mermaid
sequenceDiagram
    participant User as "Python User Code"
    participant API as "Python API"
    participant Channel as "ChannelImpl"
    participant Queue as "Command Queue"
    participant Worker as "Worker Thread"
    participant Dispatcher as "Operation Dispatcher"
    participant Backend as "Backend (MegDNN)"
    
    User->>API: Call operation (e.g., add(x, y))
    API->>Channel: apply_op(OpDef, inputs)
    Channel->>Channel: Create ApplyOp command
    Channel->>Queue: Add command to queue
    
    alt async_level = 0
        Channel->>Worker: Wait for completion
        Worker->>Dispatcher: Execute command
        Dispatcher->>Backend: Run computation
        Backend->>Worker: Return result
        Worker->>Channel: Store result
        Channel->>API: Return result
    else async_level > 0
        Channel->>API: Return handle immediately
        Note over Queue,Worker: Asynchronous execution
        Queue->>Worker: Process command
        Worker->>Dispatcher: Execute command
        Dispatcher->>Backend: Run computation
        Backend->>Worker: Return result
        Worker->>Channel: Store result
    end
    
    API->>User: Return result or handle
```

Sources: [imperative/src/impl/interpreter/interpreter_impl.cpp:430-485](), [imperative/src/impl/interpreter/interpreter_impl.cpp:782-935]()

### Dispatch Modes

The system supports two main dispatch modes:

1. **DEFAULT_CPU**: Operations are executed directly on the CPU in the channel thread. This is typically used for small tensors or simple operations where the overhead of dispatching to a worker thread would outweigh the benefits.

2. **KERNEL**: Operations are dispatched to the appropriate backend (CPU, CUDA, etc.) through the worker thread. This mode supports asynchronous execution and is used for most operations.

The dispatch mode for an operation is determined by the `decide_dispatch_mode` method of the operation's trait, which considers factors like tensor size, device, and operation complexity.

Sources: [imperative/src/include/megbrain/imperative/op_def.h:14](), [imperative/src/impl/interpreter/interpreter_impl.cpp:256-327](), [imperative/src/impl/interpreter/interpreter_impl.cpp:352-427]()

### Asynchronous Execution Levels

The Interpreter supports different levels of asynchronous execution:

| async_level | Description |
|-------------|-------------|
| 0 | Fully synchronous execution. Operations block until completed. |
| 1 | Partially asynchronous. Shape inference is performed synchronously, but computation can be asynchronous. |
| 2 | Fully asynchronous. Both shape inference and computation are performed asynchronously. |

The async level can be configured using the `set_option` method.

Sources: [imperative/src/impl/interpreter/interpreter_impl.cpp:416-427](), [imperative/python/test/unit/core/test_interpreter.py:13-31]()

## Tensor Management

Tensors in the execution system are managed through a hierarchy of abstractions.

```mermaid
flowchart TD
    classDef tensorClass fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    TensorInfo["TensorInfo\n(Metadata storage)"]:::tensorClass --> |"references"| PhysicalTensor["Tensor\n(Physical tensor)"]:::tensorClass
    PhysicalTensor --> |"stores device data"| DeviceTensor["DeviceTensorND\n(Device tensor)"]:::tensorClass
    PhysicalTensor --> |"may have cached"| HostTensor["HostTensorND\n(Host tensor)"]:::tensorClass
    
    DeviceTensor --> |"allocated on"| Blob["Blob\n(Memory allocation)"]:::tensorClass
    Blob --> |"types"| BlobTypes["OwnedBlob\nBorrowedBlob"]:::tensorClass
    
    TensorInfo --> |"has status"| Status["Status\n(Allocated, Produced,\nDropped, Deleted)"]:::tensorClass
    TensorInfo --> |"contains"| Metadata["Metadata\n(shape, dtype, device)"]:::tensorClass
    TensorInfo --> |"may have"| ComputePath["ComputePath\n(For regeneration)"]:::tensorClass
```

Sources: [imperative/src/impl/interpreter/tensor_info.h](), [imperative/src/include/megbrain/imperative/physical_tensor.h](), [imperative/src/impl/physical_tensor.cpp]()

### TensorInfo Structure

`TensorInfo` is the central structure that holds tensor metadata and status:

```
struct TensorInfo {
    uint64_t id;                // Unique identifier
    std::string name;           // Name for debugging
    TensorPtr ptr;              // Pointer to physical tensor
    LogicalTensorDesc desc;     // Shape, dtype, device info
    Status status;              // Allocated, Produced, Dropped, Deleted
    EvictType evict_type;       // NONE, DROP
    HostTensorND h_value;       // Optional cached host value
    ComputePath* producer;      // Path to regenerate this tensor
    std::vector<ComputePath*> users; // Tensors that use this tensor
    // DTR-related fields
    size_t pinned;              // Pin count to prevent eviction
    size_t recompute_times;     // Times this tensor has been recomputed
    size_t ref_cnt;             // Reference count for auto-drop
    std::shared_ptr<DsuNode> dsu_ptr; // Pointer to DSU component
};
```

Sources: [imperative/src/impl/interpreter/tensor_info.h:35-173]()

### Tensor Lifecycle

A tensor in the system goes through several states during its lifecycle:

1. **Allocated**: Tensor metadata is allocated but no memory is assigned yet.
2. **Produced**: Tensor has memory allocated and data has been computed.
3. **Dropped**: Tensor is marked for eviction (memory may be released).
4. **Deleted**: Tensor is fully removed from the system.

The system tracks dependencies between tensors to ensure that memory is managed correctly. When a tensor is deleted, its users are notified so they can adjust their references.

Sources: [imperative/src/impl/interpreter/interpreter_impl.cpp:626-666](), [imperative/src/impl/interpreter/interpreter_impl.cpp:668-702]()

## Profiling System

The Interpreter includes a built-in profiling system for performance analysis and debugging.

```mermaid
flowchart TD
    classDef profilerClass fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    UserCode["User Code"] --> |"Enables"| Profiler["Profiler"]:::profilerClass
    
    Profiler --> |"Records"| Events["Events\n(Tensor, Op, Device)"]:::profilerClass
    Events --> |"Collected in"| ResultBundle["Result Bundle"]:::profilerClass
    
    ResultBundle --> |"Dump as"| ChromeTimeline["Chrome Timeline\n(chrome_timeline.json)"]:::profilerClass
    ResultBundle --> |"Dump as"| MemoryFlow["Memory Flow\n(memory_flow.svg)"]:::profilerClass
    
    subgraph EventTypes["Event Types"]
        direction TB
        TensorEvents["Tensor Events\n(Create, Produce, Release)"]:::profilerClass
        OpEvents["Op Events\n(Dispatch, Execute, Wait)"]:::profilerClass
        DeviceEvents["Device Events\n(Kernel launch, Sync)"]:::profilerClass
    end
    
    Events --> EventTypes
```

Sources: [imperative/src/include/megbrain/imperative/profiler.h](), [imperative/src/impl/profiler.cpp](), [imperative/python/megengine/utils/profiler.py]()

### Recording Events

The profiler records various events during execution:

1. **Tensor Events**: Creation, production, release, and eviction of tensors.
2. **Operation Events**: Dispatch, execution, and completion of operations.
3. **Device Events**: Kernel launches, memory allocation, and synchronization.

These events can be used to analyze performance bottlenecks, memory usage patterns, and execution flow.

Sources: [imperative/src/impl/profiler/events.h](), [imperative/src/impl/profiler/chrome_timeline.cpp]()

### Python Integration

The profiling system is integrated with Python through the `megengine.utils.profiler` module, which provides a convenient context manager for profiling:

```python
from megengine.utils.profiler import Profiler

with Profiler(path="profile", with_backtrace=True) as profiler:
    # Code to be profiled
    # Operations will be recorded with stacktraces
```

The profiler can output profiles in different formats, such as Chrome Timeline for visualization in Chrome DevTools.

Sources: [imperative/python/megengine/utils/profiler.py:33-59](), [imperative/python/megengine/utils/profiler.py:71-105]()

## Configuration Options

The Interpreter provides various configuration options to control its behavior:

| Option | Description |
|--------|-------------|
| `async_level` | Level of asynchronous execution (0-2) |
| `enable_dtr_auto_drop` | Enable automatic tensor dropping for memory optimization |
| `dtr_evictee_minimum_size` | Minimum size for tensors to be considered for eviction |
| `dtr_eviction_threshold` | Memory threshold to trigger eviction |
| `enable_host_compute` | Enable computation on host CPU for small tensors |
| `disable_memory_forwarding` | Disable memory forwarding optimization |

These options can be set through the `set_option` method on the Channel or through the Python API.

Sources: [imperative/src/impl/interpreter/option_manager.h](), [imperative/src/impl/interpreter/interpreter_impl.cpp:588-618](), [imperative/python/megengine/dtr/dtr.py]()

## Relationship with Other Components

The Interpreter and Execution Engine interacts with several other components in MegEngine:

1. **Tensor System**: Provides the tensor abstractions that the Interpreter operates on.
2. **CompNode System**: Handles device abstraction and execution.
3. **MegDNN**: Provides the backend implementations for operations.
4. **Proxy Graph**: Used for gradient computation and static shape inference.
5. **Dynamic Tensor Release (DTR)**: Optimizes memory usage during execution.

The Interpreter sits at the center of these components, orchestrating their interaction to provide a seamless execution experience.

Sources: [imperative/src/impl/interpreter/interpreter_impl.cpp](), [imperative/src/impl/physical_tensor.cpp](), [imperative/src/impl/proxy_graph.cpp]()

---

# Page: Dynamic Tensor Release (DTR)

# Dynamic Tensor Release (DTR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/dtr/dtr.py](imperative/python/megengine/dtr/dtr.py)
- [imperative/python/megengine/utils/profiler.py](imperative/python/megengine/utils/profiler.py)
- [imperative/python/test/integration/test_dtr.py](imperative/python/test/integration/test_dtr.py)
- [imperative/python/test/integration/test_grad_detach.py](imperative/python/test/integration/test_grad_detach.py)
- [imperative/python/test/unit/core/test_interpreter.py](imperative/python/test/unit/core/test_interpreter.py)
- [imperative/src/impl/interpreter/commands.h](imperative/src/impl/interpreter/commands.h)
- [imperative/src/impl/interpreter/interpreter_impl.cpp](imperative/src/impl/interpreter/interpreter_impl.cpp)
- [imperative/src/impl/interpreter/interpreter_impl.h](imperative/src/impl/interpreter/interpreter_impl.h)
- [imperative/src/impl/interpreter/option_manager.h](imperative/src/impl/interpreter/option_manager.h)
- [imperative/src/impl/interpreter/tensor_info.h](imperative/src/impl/interpreter/tensor_info.h)
- [imperative/src/impl/profiler.cpp](imperative/src/impl/profiler.cpp)
- [imperative/src/impl/profiler/chrome_timeline.cpp](imperative/src/impl/profiler/chrome_timeline.cpp)
- [imperative/src/impl/profiler/events.h](imperative/src/impl/profiler/events.h)
- [imperative/src/impl/profiler/formats.h](imperative/src/impl/profiler/formats.h)
- [imperative/src/impl/profiler/memory_chunk.cpp](imperative/src/impl/profiler/memory_chunk.cpp)
- [imperative/src/impl/profiler/states.h](imperative/src/impl/profiler/states.h)
- [imperative/src/include/megbrain/imperative/interpreter.h](imperative/src/include/megbrain/imperative/interpreter.h)
- [imperative/src/include/megbrain/imperative/profiler.h](imperative/src/include/megbrain/imperative/profiler.h)
- [imperative/src/include/megbrain/imperative/utils/to_string.h](imperative/src/include/megbrain/imperative/utils/to_string.h)

</details>



Dynamic Tensor Release (DTR) is MegEngine's memory optimization system that dynamically releases and regenerates tensors to reduce memory consumption during deep learning model execution. This document explains how DTR works, its configuration options, and how to use it effectively. For general memory management in MegEngine, see [Memory Management](#4.2).

## Overview

Deep learning models, especially during training, can consume large amounts of memory. DTR addresses this challenge by intelligently evicting tensors from memory when they're not immediately needed and recomputing them later if required. This trade-off between computation and memory usage enables training of larger models with limited memory resources.

### Key Features

- **Automatic Memory Monitoring**: DTR tracks GPU memory usage and automatically triggers tensor eviction when a configurable threshold is exceeded
- **Smart Tensor Selection**: Uses a heuristic approach to select the optimal tensors to evict based on recomputation cost, size, and usage patterns
- **Transparent Regeneration**: Automatically recomputes evicted tensors when they're needed again
- **Configurable Parameters**: Allows fine-tuning of memory thresholds and eviction behaviors

## DTR Architecture

DTR is implemented as part of MegEngine's interpreter system, which handles the execution of operations in the imperative execution engine.

### System Components

```mermaid
flowchart TB
    subgraph "DTR System"
        direction TB
        DynamicSublinear["DynamicSublinear"]
        Candidates["Candidate Tensors"]
        DSU["DSU Tracking System"]
        EvictionLogic["Eviction Logic"]
        RegenerationLogic["Regeneration Logic"]
        AutoEvict["Auto Eviction"]

        DynamicSublinear --- Candidates
        DynamicSublinear --- DSU
        DynamicSublinear --- EvictionLogic
        DynamicSublinear --- RegenerationLogic
        DynamicSublinear --- AutoEvict
    end

    subgraph "Interpreter System"
        ChannelImpl["ChannelImpl"]
        TensorInfo["TensorInfo"]
        ComputePath["ComputePath"]
        
        ChannelImpl --> TensorInfo
        TensorInfo --> ComputePath
    end

    subgraph "Memory Management"
        MemoryMonitoring["Memory Usage Monitoring"]
        ThresholdCheck["Threshold Checking"]
        
        MemoryMonitoring --> ThresholdCheck
    end

    ChannelImpl --> DynamicSublinear
    DynamicSublinear --> MemoryMonitoring
    TensorInfo --> Candidates
    ComputePath --> RegenerationLogic
```

Sources: [imperative/src/impl/interpreter/interpreter_impl.h:197-311](), [imperative/src/impl/interpreter/interpreter_impl.cpp:986-1019]()

### Key Data Structures

#### The TensorInfo Structure

TensorInfo maintains the state of a tensor, including its eviction status and computation path, which is crucial for the DTR system.

```mermaid
classDiagram
    class TensorInfo {
        +uint64_t id
        +TensorPtr ptr
        +LogicalTensorDesc desc
        +EvictType evict_type
        +Status status
        +HostTensorND h_value
        +size_t pinned
        +size_t recompute_times
        +size_t ref_cnt
        +std::shared_ptr~DsuNode~ dsu_ptr
        +ComputePath* producer
        +SmallVector~ComputePath*~ users
        +size_t cand_index
        +bool shape_valid()
        +void update_layout()
    }

    class ComputePath {
        +uint64_t id
        +std::shared_ptr~OpDef~ op
        +SmallVector~TensorInfo*~ inputs
        +SmallVector~TensorInfo*~ outputs
        +size_t ref_cnt()
        +static ComputePath* make()
    }

    class DsuNode {
        +std::shared_ptr~DsuNode~ parent
        +double t
        +bool is_root()
    }

    class EvictType {
        <<enumeration>>
        NONE
        DROP
    }

    TensorInfo --> ComputePath : producer
    TensorInfo --> EvictType : evict_type
    TensorInfo --> DsuNode : dsu_ptr
    ComputePath --> TensorInfo : inputs/outputs
```

Sources: [imperative/src/impl/interpreter/tensor_info.h:11-182]()

#### The DynamicSublinear Structure

The DynamicSublinear structure implements the core DTR algorithms for eviction and regeneration.

```mermaid
classDiagram
    class DynamicSublinear {
        +TensorInfo* find_best_tensor(bool)
        +double estimate_neighbor_cost(TensorInfo*)
        +void update_used_time(TensorInfo*)
        +void merge(DsuNode&, DsuNode&)
        +std::shared_ptr~DsuNode~ find_father(DsuNode&)
        +void update_dsu_after_recompute(TensorInfo*)
        +void update_dsu_after_evict(TensorInfo*)
        +void pin(TensorInfo[])
        +void unpin(TensorInfo[])
        +void insert_candidate(TensorInfo*)
        +void erase_candidate(TensorInfo*)
        +double estimate_timestamp
        +CompNode comp_node
        +SmallVector~TensorInfo*~ candidates
        +bool is_bad_op(string)
    }

    DynamicSublinear --> "TensorInfo" : candidates
```

Sources: [imperative/src/impl/interpreter/interpreter_impl.h:204-307]()

## DTR Workflow

The following diagram illustrates the typical workflow of DTR:

```mermaid
sequenceDiagram
    participant User
    participant Python_API as "Python DTR API"
    participant Channel as "ChannelImpl"
    participant Memory as "Memory Monitor"
    participant DTR as "DynamicSublinear"
    participant Tensor as "TensorInfo"
    
    User->>Python_API: enable()
    Python_API->>Channel: set_option("enable_dtr_auto_drop", 1)
    Python_API->>Channel: set_option("enable_drop", 1)
    Python_API->>Channel: set_option("record_computing_path", 1)
    
    Note over Channel,Tensor: During normal operation
    Channel->>Tensor: apply_op()
    Channel->>Memory: Check memory usage
    
    alt Memory exceeds threshold
        Memory->>DTR: auto_evict()
        DTR->>DTR: find_best_tensor()
        DTR->>Tensor: do_drop()
        Note over Tensor: Tensor is evicted
    end
    
    User->>Tensor: Access evicted tensor
    Tensor->>DTR: regenerate()
    DTR->>Channel: flush_apply_stack()
    Channel->>Channel: do_apply_op()
    Note over Tensor: Tensor is recomputed
```

Sources: [imperative/src/impl/interpreter/interpreter_impl.cpp:987-1019](), [imperative/src/impl/interpreter/interpreter_impl.cpp:772-786](), [imperative/python/megengine/dtr/dtr.py:112-124]()

## Eviction and Regeneration Mechanism

### Tensor Eviction Process

1. **Monitoring**: DTR continuously monitors memory usage
2. **Threshold Check**: When memory usage exceeds the configured threshold, `auto_evict()` is triggered
3. **Selection**: The `find_best_tensor()` method selects the optimal tensor to evict based on an evaluation function
4. **Eviction**: Selected tensor is marked as evicted and its memory is released

```mermaid
flowchart TB
    MonitorMem["Monitor Memory Usage"] --> CheckThreshold["Check If Memory > Threshold"]
    CheckThreshold -->|"Yes"| FindTensor["Find Best Tensor to Evict"]
    FindTensor --> EvalTensors["Evaluate Tensors using Heuristic"]
    EvalTensors --> SelectBest["Select Tensor with Best Score"]
    SelectBest --> EvictTensor["Evict Tensor (do_drop)"]
    EvictTensor --> UpdateDSU["Update DSU Tracking"]
    UpdateDSU --> MonitorMem
    
    CheckThreshold -->|"No"| MonitorMem
```

Sources: [imperative/src/impl/interpreter/interpreter_impl.cpp:986-1019](), [imperative/src/impl/interpreter/interpreter_impl.cpp:650-666]()

### Tensor Regeneration Process

1. **Access Detection**: When an evicted tensor is accessed, the system detects it needs regeneration
2. **Path Retrieval**: The computation path that produced the tensor is retrieved
3. **Recomputation**: The tensor is recomputed using its stored computation path
4. **DSU Update**: The disjoint-set tracking is updated to reflect the recomputation

```mermaid
flowchart TB
    AccessTensor["Access Tensor"] --> CheckStatus["Check If Tensor is Evicted"]
    CheckStatus -->|"Yes"| Regenerate["Call regenerate()"]
    Regenerate --> GetPath["Retrieve Computation Path"]
    GetPath --> PushStack["Push to Apply Stack"]
    PushStack --> FlushStack["Flush Apply Stack"]
    FlushStack --> Recompute["Recompute Tensor (do_apply_op)"]
    Recompute --> UpdateDSU["Update DSU After Recompute"]
    
    CheckStatus -->|"No"| UseDirectly["Use Tensor Directly"]
```

Sources: [imperative/src/impl/interpreter/interpreter_impl.cpp:772-786](), [imperative/src/impl/interpreter/interpreter_impl.cpp:937-935]()

## Smart Tensor Selection

DTR uses a sophisticated heuristic to select which tensors to evict, balancing several factors:

```mermaid
flowchart TD
    FindBest["find_best_tensor()"] --> FilterCandidates["Filter Candidate Tensors"]
    FilterCandidates --> CheckPinned["Filter Out Pinned Tensors"]
    CheckPinned --> CheckEvicted["Filter Out Already Evicted"]
    CheckEvicted --> EvalLoop["Loop Through Candidates"]
    
    subgraph "For Each Candidate"
        EvalFunc["Calculate Evaluation Score"]
        Compute["Compute Cost (higher = worse)"]
        Memory["Memory Size (higher = better)"]
        TimeSince["Time Since Last Used (higher = better)"]
        RecompCount["Recomputation Count (higher = worse)"]
        
        EvalFunc --> Compute
        EvalFunc --> Memory
        EvalFunc --> TimeSince
        EvalFunc --> RecompCount
    end
    
    EvalLoop --> EvalFunc
    EvalLoop --> SelectBest["Select Tensor with Best Score"]
    
    SelectBest --> ReturnBest["Return Best Tensor"]
```

The evaluation function balances:
- Computational cost of regenerating the tensor
- Memory size of the tensor
- Time since the tensor was last used
- Number of times the tensor has been recomputed

Sources: [imperative/src/impl/interpreter/tensor_info.h:121-128](), [imperative/src/impl/interpreter/interpreter_impl.h:215-216]()

## Configuring DTR

### Python API

DTR can be configured through the Python API:

```python
import megengine as mge

# Enable/disable DTR
mge.dtr.enable()
mge.dtr.disable()

# Configure eviction threshold (when to start evicting)
mge.dtr.eviction_threshold = "2GB"  # String format with unit
mge.dtr.eviction_threshold = 2147483648  # Integer format in bytes

# Configure minimum size for candidate tensors
mge.dtr.evictee_minimum_size = "4MB"
mge.dtr.evictee_minimum_size = 4194304

# Enable optimization for large models
mge.dtr.enable_sqrt_sampling = True
```

Sources: [imperative/python/megengine/dtr/dtr.py:24-124]()

### Configuration Options

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `eviction_threshold` | Memory threshold that triggers eviction | 0 (disabled) |
| `evictee_minimum_size` | Minimum tensor size to be considered for eviction | 1 MB |
| `enable_sqrt_sampling` | Whether to use sqrt sampling optimization | False |

Sources: [imperative/python/megengine/dtr/dtr.py:8-10](), [imperative/src/impl/interpreter/option_manager.h:39-46]()

## Implementation Details

### Core Classes and Functions

| Component | Location | Purpose |
|-----------|----------|---------|
| `DynamicSublinear` | `ChannelImpl` | Main DTR implementation |
| `auto_evict()` | `ChannelImpl` | Triggers tensor eviction |
| `do_drop()` | `ChannelImpl` | Performs tensor eviction |
| `regenerate()` | `ChannelImpl` | Triggers tensor regeneration |
| `find_best_tensor()` | `DynamicSublinear` | Selects tensor for eviction |
| `TensorInfo` | Separate class | Stores tensor metadata |
| `ComputePath` | Inside `TensorInfo` | Records tensor creation path |

Sources: [imperative/src/impl/interpreter/interpreter_impl.h:204-307](), [imperative/src/impl/interpreter/interpreter_impl.cpp:986-1019](), [imperative/src/impl/interpreter/tensor_info.h:11-182]()

### Disjoint Set Union (DSU) System

DTR uses a DSU data structure to track tensor relationships and optimize eviction decisions:

```mermaid
flowchart TD
    subgraph "DSU Tracking System"
        direction TB
        FindFather["find_father()"]
        Merge["merge()"]
        UpdateRecompute["update_dsu_after_recompute()"]
        UpdateEvict["update_dsu_after_evict()"]
        
        Merge --> FindFather
        UpdateRecompute --> FindFather
        UpdateEvict --> FindFather
        UpdateEvict --> Merge
    end
    
    subgraph "DSU Usage"
        EvictDecision["Eviction Decision"]
        CostEstimation["Recomputation Cost Estimation"]
        GroupTracking["Tensor Group Tracking"]
        
        EvictDecision --> CostEstimation
        CostEstimation --> GroupTracking
    end
    
    DSU_System["DSU Tracking System"] --> DSU_Usage["DSU Usage"]
```

Sources: [imperative/src/impl/interpreter/interpreter_impl.h:233-259]()

### Profiling and Debugging

The DTR system integrates with MegEngine's profiler, allowing users to analyze memory usage patterns and DTR behavior:

```mermaid
flowchart LR
    Profiler["MegEngine Profiler"] -- "Records" --> Event["DTR Events"]
    Event --> AutoEvict["AutoEvictEvent"]
    Event --> TensorRelease["TensorReleaseEvent"]
    Event --> Regenerate["ReGenEvent"]
    
    AutoEvict --> Timeline["Chrome Timeline Visualization"]
    TensorRelease --> Timeline
    Regenerate --> Timeline
    
    Timeline -- "Analyze" --> User["User"]
```

Sources: [imperative/src/impl/profiler/chrome_timeline.cpp:361-405](), [imperative/python/megengine/utils/profiler.py:33-180]()

## Example Usage

Here's a typical example of using DTR with a large model:

```python
import megengine as mge
import megengine.functional as F
import megengine.module as M
from megengine.autodiff import GradManager

# Configure DTR
mge.dtr.eviction_threshold = "4GB"  # Set memory threshold
mge.dtr.evictee_minimum_size = "2MB"  # Only consider tensors >= 2MB
mge.dtr.enable_sqrt_sampling = True  # Enable optimization
mge.dtr.enable()  # Activate DTR

# Create and train your model
model = create_large_model()
optimizer = mge.optimizer.SGD(model.parameters(), lr=0.01)
gm = GradManager().attach(model.parameters())

# Training loop with DTR active
for epoch in range(num_epochs):
    for batch in dataloader:
        data, label = batch
        with gm:
            pred = model(data)
            loss = F.loss.cross_entropy(pred, label)
            gm.backward(loss)
        optimizer.step()
        optimizer.clear_grad()

# Disable DTR when done
mge.dtr.disable()
```

Sources: [imperative/python/test/integration/test_dtr.py:105-140]()

## Limitations and Considerations

1. **Operator Blacklist**: Some operators like distributed operators, inplace operators, and random generators cannot be recomputed and are excluded from DTR

2. **Memory/Computation Trade-off**: DTR trades computation time for memory savings - appropriate thresholds should be set based on hardware capabilities

3. **Overhead**: DTR introduces some overhead due to tensor tracking and evaluation, but this is typically minimal compared to the memory benefits

Sources: [imperative/src/impl/interpreter/interpreter_impl.h:296-306]()

---

# Page: Computing Graph System

# Computing Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/impl/graph/bases.cpp](src/core/impl/graph/bases.cpp)
- [src/core/impl/graph/cg_impl.cpp](src/core/impl/graph/cg_impl.cpp)
- [src/core/impl/graph/cg_impl.h](src/core/impl/graph/cg_impl.h)
- [src/core/impl/graph/eager_eval.cpp](src/core/impl/graph/eager_eval.cpp)
- [src/core/impl/graph/grad_manager.cpp](src/core/impl/graph/grad_manager.cpp)
- [src/core/impl/graph/operator_node.cpp](src/core/impl/graph/operator_node.cpp)
- [src/core/impl/graph/seq_comp_node_opt_impl.cpp](src/core/impl/graph/seq_comp_node_opt_impl.cpp)
- [src/core/impl/graph/seq_comp_node_opt_impl.h](src/core/impl/graph/seq_comp_node_opt_impl.h)
- [src/core/impl/graph/static_infer_impl.cpp](src/core/impl/graph/static_infer_impl.cpp)
- [src/core/impl/graph/static_infer_impl.h](src/core/impl/graph/static_infer_impl.h)
- [src/core/impl/graph/symbol_var.cpp](src/core/impl/graph/symbol_var.cpp)
- [src/core/impl/graph/topo_sort.cpp](src/core/impl/graph/topo_sort.cpp)
- [src/core/impl/graph/var_node.cpp](src/core/impl/graph/var_node.cpp)
- [src/core/impl/graph/var_node_mem_mgr.cpp](src/core/impl/graph/var_node_mem_mgr.cpp)
- [src/core/impl/graph/var_node_mem_mgr.h](src/core/impl/graph/var_node_mem_mgr.h)
- [src/core/impl/graph/var_node_mem_mgr/defrag.cpp](src/core/impl/graph/var_node_mem_mgr/defrag.cpp)
- [src/core/include/megbrain/graph/cg.h](src/core/include/megbrain/graph/cg.h)
- [src/core/include/megbrain/graph/operator_node.h](src/core/include/megbrain/graph/operator_node.h)
- [src/core/include/megbrain/graph/seq_comp_node_opt.h](src/core/include/megbrain/graph/seq_comp_node_opt.h)
- [src/core/include/megbrain/graph/var_node.h](src/core/include/megbrain/graph/var_node.h)
- [src/core/include/megbrain/utils/mempool.h](src/core/include/megbrain/utils/mempool.h)
- [src/core/test/graph/misc.cpp](src/core/test/graph/misc.cpp)

</details>



The Computing Graph System is a core component of MegEngine that enables the representation, compilation, and execution of computational graphs. It provides the foundation for both training and inference by managing the flow of data and operations in a static graph model.

For comparison with the dynamic/imperative execution model, see [Interpreter and Execution Engine](#3.1). For dynamic tensor memory management, see [Dynamic Tensor Release (DTR)](#3.2).

## Core Architecture

The Computing Graph System revolves around a directed graph structure where nodes represent operations (operators) and edges represent data flow (tensors).

### Graph Components Diagram

```mermaid
classDiagram
    class ComputingGraph {
        <<abstract>>
        +compile(OutputSpec) AsyncExecutable*
        +insert_opr(OperatorNodeBase*) OperatorNodeBase*
        +static_infer_manager() StaticInferManager&
        +options() Options&
    }
    
    class ComputingGraphImpl {
        -var_node_mem_manager VarNodeMemManager
        -static_infer_manager_impl StaticInferManagerImpl
        -topo_sorter TopoSorter
        -seq_comp_node_opt SeqCompNodeOptimizerImpl
        +compile_prepare(OutputSpec) CompileState
        +compile_commit(CompileState) AsyncExecutable*
    }
    
    class OperatorNodeBase {
        -input VarNodeArray
        -output VarNodeArray
        +execute(ExecEnv&) void
        +init_output_mem_plan() void
        +node_prop() NodeProp&
    }
    
    class VarNode {
        -shape TensorShape
        -comp_node CompNode
        -mem_plan MemAllocPlan
        -dev_tensor DeviceTensorND
        -flag Flag
        +shape(TensorShape&) VarNode&
        +dev_tensor() DeviceTensorND&
        +add_flag(Flag) VarNode&
    }
    
    class AsyncExecutable {
        <<interface>>
        +execute() void
        +wait() void
    }
    
    class ComputingSequence {
        -opr_seq OprNodeArray
        -output_vars VarNodeArray
        -extra_info CompSeqExtraInfo
        +execute() void
        +wait() void
    }
    
    ComputingGraph <|-- ComputingGraphImpl
    AsyncExecutable <|-- ComputingSequence
    ComputingGraphImpl --> ComputingSequence : creates
    ComputingGraph --> OperatorNodeBase : inserts
    OperatorNodeBase -- VarNode : produces/consumes
```

Sources: 
- [src/core/include/megbrain/graph/cg.h:167-706]()
- [src/core/impl/graph/cg_impl.h:17-276]()
- [src/core/include/megbrain/graph/operator_node.h:134-305]()
- [src/core/include/megbrain/graph/var_node.h:34-594]()

The key components are:

1. **ComputingGraph**: Abstract interface for creating and managing a computational graph.
2. **ComputingGraphImpl**: Concrete implementation of ComputingGraph.
3. **OperatorNodeBase**: Base class for all operators in the graph, defining computation.
4. **VarNode**: Represents variables (tensors) in the graph, serving as inputs/outputs of operators.
5. **AsyncExecutable**: Interface for executing compiled graphs.
6. **ComputingSequence**: Implementation of AsyncExecutable that runs a sequence of operators.

## Graph Construction

Creating a computational graph involves instantiating a ComputingGraph and inserting operations into it. Each operation produces VarNode outputs that can be connected to other operations.

### Graph Construction Workflow

```mermaid
sequenceDiagram
    participant User
    participant Graph as "ComputingGraph"
    participant Operator as "OperatorNodeBase"
    participant Var as "VarNode"
    
    User->>Graph: ComputingGraph::make()
    User->>Graph: insert_opr(std::unique_ptr<Operator>)
    Graph->>Operator: set_inserted_in_graph()
    Graph->>Operator: init_output_comp_node()
    Graph->>Operator: init_output_dtype()
    Graph->>Operator: init_output_static_infer_desc()
    Note over Graph,Operator: Register static inference
    Graph->>Operator: init_rt_force_dynamic_mem_alloc_imply_chain()
    Note over Graph,Operator: Update output shapes
    Graph-->>User: Return inserted operator
    User->>Graph: Insert more operators...
```

Sources:
- [src/core/impl/graph/cg_impl.cpp:314-444]()
- [src/core/impl/graph/operator_node.cpp:74-302]()

When inserting an operator into the graph:

1. The operator is registered in the graph
2. Output variables (VarNodes) are initialized with:
   - Computing node assignments (where the computation happens)
   - Data types
   - Static inference descriptors (for shape and value inference)
   - Memory planning strategies

## Memory Management

The Computing Graph System employs a sophisticated memory management strategy to optimize memory usage for both static and dynamic shapes.

### Memory Management Architecture

```mermaid
classDiagram
    class VarNodeMemManager {
        -static_dev_mem_mgr StaticDeviceMemoryManager*
        -sys_alloc_static_vars ThinHashSet<VarNode*>
        -seq_mem_opt SeqMemOptimizer
        +alloc_var_node_mem_static() bool
        +alloc_var_node_mem_dynamic(ExecEnv, OperatorNodeBase*) void
        +on_var_node_device_comp_finish(VarNode*, bool) void
        +update_static_alloc_plan() bool
    }
    
    class StaticDeviceMemoryManager {
        -storage CompNode::UnorderedMap<DeviceTensorStorage>
        -allocator DeviceMemoryAllocator*
        -version size_t
        +alloc(ComputingGraph*, CompNode, size_t, size_t) DeviceTensorStorage&
        +clear_all() size_t
    }
    
    class DeviceMemoryAllocator {
        +alloc_static(ComputingGraph*, DeviceTensorStorage&, size_t) void
        +alloc_dynamic(VarNode*, DeviceTensorStorage&, size_t) void
        +static_alloc_version(ComputingGraph*) size_t
    }
    
    class MemAllocPlan {
        -chunk Chunk*
        -layout TensorLayout
        -offset_byte size_t
        +assign(MemAllocPlan&) MemAllocPlan&
        +assign_for_forward(MemAllocPlan&, SubTensorSpec&) MemAllocPlan&
        +reset_from_owner_var() MemAllocPlan&
        +release_chunk() MemAllocPlan&
    }
    
    class VarNode {
        -mem_plan MemAllocPlan
        -dev_tensor DeviceTensorND
        -flag Flag
        -refcnt atomic_size_t
        +init_mem_plan() MemAllocPlan&
        +shape_alloc(TensorShape&) VarNode&
        +set_fwd_in2out_readonly(VarNode*, SubTensorSpec&) bool
        +set_fwd_in2out_writable(VarNode*) VarNode&
    }
    
    VarNodeMemManager --> StaticDeviceMemoryManager : uses
    StaticDeviceMemoryManager --> DeviceMemoryAllocator : uses
    VarNodeMemManager --> VarNode : manages memory for
    VarNode --> MemAllocPlan : has
```

Sources:
- [src/core/impl/graph/var_node_mem_mgr.h:33-274]()
- [src/core/impl/graph/var_node_mem_mgr.cpp:33-121]()
- [src/core/include/megbrain/graph/var_node.h:34-191]()
- [src/core/impl/graph/var_node.cpp:9-196]()

Key memory management features:

1. **Static Allocation**: For variables with known shapes, memory is pre-allocated before graph execution to minimize runtime overhead.
   ```cpp
   // VarNodeMemManager pre-allocates memory through plan_chunk_allocation()
   bool VarNodeMemManager::update_static_alloc_plan() {
       // ...
       m_seq_mem_opt.plan_chunk_allocation()
       // ...
   }
   ```

2. **Dynamic Allocation**: For variables with shapes determined at runtime, memory is allocated during execution.
   ```cpp
   // Memory is allocated dynamically by alloc_var_node_mem_dynamic()
   void VarNodeMemManager::alloc_var_node_mem_dynamic(ExecEnv& env, OperatorNodeBase* opr) {
       // ...
   }
   ```

3. **Memory Forwarding**: Output variables can reuse the memory of input variables when possible.
   ```cpp
   // VarNode can forward memory from another VarNode
   bool VarNode::set_fwd_in2out_readonly(VarNode* input, const SubTensorSpec& sub) {
       // ...
   }
   VarNode& VarNode::set_fwd_in2out_writable(VarNode* input) {
       // ...
   }
   ```

4. **Reference Counting**: A variable's memory is released when no longer needed.
   ```cpp
   // References to variables are tracked and memory is released when refcount reaches zero
   void VarNodeMemManager::on_var_node_device_comp_finish(VarNode* var, bool compute_enabled) {
       // decrements refcount and releases memory if needed
   }
   ```

## Graph Compilation

Graph compilation is the process of transforming the logical graph into an executable form. The `compile()` method transforms the graph into an `AsyncExecutable` that can be executed efficiently.

### Compilation Process

```mermaid
flowchart TB
    A["ComputingGraph::compile(OutputSpec)"] --> B["compile_prepare(OutputSpec)"]
    B --> C["get_dest_vars_from_out_spec(OutputSpec)"]
    C --> D["Apply graph optimizations"]
    D --> E["topo_sorter().get_comp_seq(dest_vars)"]
    E --> F["var_node_mem_manager().reset_opr_seq()"]
    F --> G["static_infer_comp_seq_manager().reset_dest()"]
    G --> H["seq_comp_node_opt.init_ready_event()"]
    H --> I["var_node_mem_manager().alloc_var_node_mem_static()"]
    I --> J["compile_commit(state)"]
    J --> K["Return AsyncExecutable"]
```

Sources:
- [src/core/impl/graph/cg_impl.cpp:450-752]()

The compilation process involves:

1. **Output Specification**: Determine which variables are requested as outputs
   ```cpp
   VarNodeArray ComputingGraphImpl::get_dest_vars_from_out_spec(
           const OutputSpec& spec, SpecialOprStat& sopr_stat) {
       // ...
   }
   ```

2. **Graph Optimization**: Apply optimizations to the graph
   ```cpp
   // Various optimization passes are applied during compilation
   if (need_opt) {
       optimizer.add_preset_passes(true, nullptr, &options());
       // ...
   }
   ```

3. **Topological Sorting**: Determine the order of operator execution
   ```cpp
   opr_seq = topo_sorter().get_comp_seq(extra_info, dest_vars);
   ```

4. **Memory Planning**: Allocate static memory for variables
   ```cpp
   var_node_mem_manager().reset_opr_seq(comp_seq->extra_info, opr_seq);
   // ...
   var_node_mem_manager().alloc_var_node_mem_static();
   ```

5. **Computing Node Optimization**: Optimize operations across computing nodes
   ```cpp
   cmpnt.seq_comp_node_opt.optimize_comp_nodes(dest_vars);
   // ...
   cmpnt.seq_comp_node_opt.init_ready_event(comp_seq->extra_info, *opr_seq);
   ```

6. **Create AsyncExecutable**: Package the compiled graph for execution
   ```cpp
   auto comp_seq = std::make_unique<ComputingSequence>(shared_from_this());
   comp_seq->setup_opr_seq(opr_seq);
   // ...
   return comp_seq;
   ```

## Static Inference System

The Static Inference System predicts shapes and values without executing the graph, which enables optimizations and early error detection.

### Static Inference Architecture

```mermaid
classDiagram
    class StaticInferManager {
        <<abstract>>
        +register_shape_infer(Tag, ShapeInferDesc) void
        +register_value_infer(Tag, ValueInferDesc) void
        +infer_shape(Tag) TensorShape&
        +infer_value(Tag) DeviceTensorND&
        +get_infer_type(Tag) InferType
    }
    
    class StaticInferManagerImpl {
        -owner_graph ComputingGraph*
        -mem_pool_const_shape_trait MemPool<TagConstShapeTrait>
        -mem_pool_shape_trait MemPool<TagShapeTrait>
        -mem_pool_value_trait MemPool<TagValueTrait>
        +get_tag_handler_for_shape(Tag) TagHandler*
        +get_tag_handler_for_value(Tag) TagHandler*
        +clear_tag_handler(Tag) void
    }
    
    class TagHandler {
        <<abstract>>
        +handler_type() TagHandlerType
        +sync_from_var() void
        +update_infer_result_version() size_t
    }
    
    class TagTraitBase {
        -is_const bool
        -infer_type InferType::Flag
        -inp_element_version size_t
        +infer(bool, bool) InpElement*
        +infer_withoutexc(VarNode**, bool) InpElement*
        +deps() TagTraitArray&
    }
    
    StaticInferManager <|-- StaticInferManagerImpl
    TagHandler <|-- TagTraitBase
    StaticInferManagerImpl --> TagHandler : manages
```

Sources:
- [src/core/impl/graph/static_infer_impl.h:17-116]()
- [src/core/impl/graph/static_infer_impl.cpp:17-77]()

The static inference system consists of:

1. **StaticInferManager**: Interface for registering and performing static inference
   ```cpp
   void register_shape_infer(Tag dest, const ShapeInferDesc& desc) override;
   void register_value_infer(Tag dest, const ValueInferDesc& desc) override;
   ```

2. **TagHandler**: Manages shape and value inference for variables
   ```cpp
   const InpElement* infer(bool recomp_mutable_srcnode, bool allow_fail);
   ```

3. **Inference Types**:
   - **CONST**: Shape or value is constant and can be precomputed
   - **RT_STATIC**: Shape or value can be determined at runtime from inputs
   - **NO_DESC**: No static inference available

4. **Benefits**:
   - Early detection of shape inconsistencies
   - Optimization of memory allocation
   - Elimination of unnecessary computations
   - Precomputation of constant values

## Graph Execution

After compilation, the graph can be executed using the returned `AsyncExecutable`.

### Execution Process

```mermaid
flowchart TB
    A["AsyncExecutable::execute()"] --> B["For each operator in sequence"]
    B --> C["Wait for input variables to be ready"]
    C --> D["Allocate memory for output variables"]
    D --> E["Execute operator"]
    E --> F["Set output variables as ready"]
    F --> G["Release memory for input variables if possible"]
    G --> H["Signal completion when all operators are executed"]
```

Sources:
- [src/core/impl/graph/operator_node.cpp:87-165]()
- [src/core/impl/graph/var_node_mem_mgr.cpp:222-265]()

The execution process involves:

1. **Input Waiting**: Wait for input variables to be ready
   ```cpp
   // Operator waits for inputs to be ready
   for (auto&& wspec : input_waiting_spec()) {
       auto runner = [this, ps = &wspec]() {
           for (VarNode* i : ps->dev_ready) {
               auto&& event = VarNodeMemManager::var_node_cn_sync_manager(i)
                                   ->busy_wait_set_ready_and_get_event();
               ps->comp_node.device_wait_event(event);
           }
           // ...
       };
       env.dispatch_on_comp_node_with_mask(wspec.comp_node, runner, nullptr);
   }
   ```

2. **Dynamic Memory Allocation**: Allocate memory for output variables
   ```cpp
   // Allocate memory for outputs
   ComputingGraphImpl::downcast(owner_graph())
           ->var_node_mem_manager()
           ->alloc_var_node_mem_dynamic(env, this);
   ```

3. **Operator Execution**: Execute the operator
   ```cpp
   // Execute the operator
   do_execute(env);
   ```

4. **Post-Execution Actions**: Handle completion and memory release
   ```cpp
   // Set variable as ready and decrement refcount of inputs
   void VarNodeMemManager::on_var_node_device_comp_finish(VarNode* var, bool compute_enabled) {
       // ...
       VarNodeMemManager::var_node_cn_sync_manager(var)->set_ready();
       // ...
       // Release memory when refcount reaches zero
       if (!--var->m_refcnt && !is_inf_refcnt_init(var)) {
           var->m_mem_plan.release_chunk();
       }
   }
   ```

5. **Asynchronous Execution**: The execution can be asynchronous, with `wait()` used to ensure completion
   ```cpp
   // Execute asynchronously
   func->execute();
   // Wait for completion
   func->wait();
   ```

## Optimization Techniques

The Computing Graph System implements several optimization techniques to improve performance and reduce resource usage.

### Memory Optimizations

1. **Static Memory Planning**: Pre-allocate and plan memory usage to minimize total memory footprint
   ```cpp
   // Plan memory allocation to minimize total memory usage
   m_seq_mem_opt.plan_chunk_allocation()
   ```

2. **Memory Forwarding**: Allow outputs to reuse input memory when possible
   ```cpp
   // Forward memory from input to output
   bool VarNode::set_fwd_in2out_readonly(VarNode* input, const SubTensorSpec& sub) {
       // ...
   }
   ```

3. **Dynamic Memory Release**: Free memory as soon as a variable is no longer needed
   ```cpp
   // Release memory when refcount reaches zero
   if (!--var->m_refcnt && !is_inf_refcnt_init(var)) {
       var->m_mem_plan.release_chunk();
   }
   ```

### Computing Node Optimizations

1. **Stream Assignment**: Assign operations to different streams for parallel execution
   ```cpp
   // Optimize computing node assignments
   void SeqCompNodeOptimizerImpl::optimize_comp_nodes(const VarNodeArray& endpoints) {
       // ...
       change_to_specific_stream(endpoints);
       // ...
   }
   ```

2. **Synchronization**: Properly synchronize operations between different computing nodes
   ```cpp
   // Set up synchronization between computing nodes
   void SeqCompNodeOptimizerImpl::init_ready_event(
           const CompSeqExtraInfo& extra_info, const OprNodeArray& seq) {
       // ...
   }
   ```

### Graph Optimizations

Various graph optimizations can be enabled through `ComputingGraph::Options::GraphOpt`:

```cpp
struct GraphOpt : GraphCommonOptimizeOptions {
    //! whether to enable JIT; JIT would also be enabled at O3
    //! this value indicates JIT level: 1 for basic elemwise opr; 2
    //! for including reduce oprs
    uint8_t jit = 0;

    //! jit configurations
    struct JITConfig {
        // ...
    } jit_config;

    //! whether to enable fine-grained TensorRT opr replace
    bool tensorrt = false;
};
```

Sources:
- [src/core/include/megbrain/graph/cg.h:97-164]()
- [src/core/impl/graph/cg_impl.cpp:469-601]()

These optimizations include:
- Float16 computation optimizations
- Operator fusion (e.g., convolution + bias + nonlinearity)
- Layout transformations for better hardware utilization
- JIT compilation for elementwise operations
- TensorRT integration for GPU acceleration

## Conclusion

The Computing Graph System provides a robust foundation for representing, optimizing, and executing computational graphs in MegEngine. It offers efficient memory management, static inference, and various optimization techniques to improve performance and reduce resource usage. By combining these features, it enables both high-performance training and efficient inference for deep learning models.

Sources:
- [src/core/include/megbrain/graph/cg.h:167-706]()
- [src/core/impl/graph/cg_impl.cpp:1-934]()
- [src/core/impl/graph/cg_impl.h:17-276]()
- [src/core/include/megbrain/graph/var_node.h:34-594]()
- [src/core/impl/graph/var_node.cpp:9-196]()
- [src/core/impl/graph/var_node_mem_mgr.cpp:33-121]()
- [src/core/impl/graph/operator_node.cpp:74-302]()
- [src/core/impl/graph/static_infer_impl.cpp:17-77]()

---

# Page: Device Abstraction

# Device Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/__init__.py](imperative/python/megengine/__init__.py)
- [imperative/python/megengine/device.py](imperative/python/megengine/device.py)
- [imperative/python/src/common.cpp](imperative/python/src/common.cpp)
- [imperative/python/test/conftest.py](imperative/python/test/conftest.py)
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
- [src/plugin/test/opr_io_dump.cpp](src/plugin/test/opr_io_dump.cpp)

</details>



## Purpose and Scope

The Device Abstraction system in MegEngine provides a unified interface for interacting with different computing hardware (CPUs, GPUs, and specialized AI accelerators). It abstracts away device-specific details and offers consistent APIs for memory management, computation execution, and synchronization across heterogeneous computing environments. This page focuses on the core abstractions that enable MegEngine to run on multiple hardware platforms seamlessly.

For information about specific optimizations for individual device types, see [CUDA Optimization](#5.3).

## Core Concepts

MegEngine's device abstraction is built around several key components:

```mermaid
graph TB
    subgraph "User-Facing API"
        PyDevice["Python Device Module"]
        TensorDevice["Tensor.device"]
    end
    
    subgraph "Device Abstraction Layer"
        CompNode["CompNode"]
        CompNodeEnv["CompNodeEnv"]
        Event["Event System"]
        Locator["Device Locators"]
    end
    
    subgraph "Device-Specific Implementations"
        CPUImpl["CPU Implementation"]
        CUDAImpl["CUDA Implementation"]
        ROCMImpl["ROCm Implementation"]
        CambriconImpl["Cambricon Implementation"]
        AtlasImpl["Atlas Implementation"]
        MultiThreadImpl["MultiThread Implementation"]
    end
    
    subgraph "Memory Management"
        MemAlloc["Memory Allocators"]
        MemPool["Memory Pools"]
        DevMemAlloc["Device Memory"]
        HostMemAlloc["Host Memory"]
    end
    
    PyDevice --> CompNode
    TensorDevice --> CompNode
    CompNode --> CompNodeEnv
    CompNode --> Event
    CompNode --> Locator
    
    CompNodeEnv --> CPUImpl
    CompNodeEnv --> CUDAImpl
    CompNodeEnv --> ROCMImpl
    CompNodeEnv --> CambriconImpl
    CompNodeEnv --> AtlasImpl
    CompNodeEnv --> MultiThreadImpl
    
    CPUImpl --> MemAlloc
    CUDAImpl --> MemAlloc
    ROCMImpl --> MemAlloc
    CambriconImpl --> MemAlloc
    AtlasImpl --> MemAlloc
    
    MemAlloc --> MemPool
    MemPool --> DevMemAlloc
    MemPool --> HostMemAlloc
```

Sources:
- [src/core/include/megbrain/comp_node.h]()
- [src/core/include/megbrain/comp_node_env.h]()
- [imperative/python/megengine/device.py]()

## CompNode: The Core Abstraction

The `CompNode` class is the fundamental abstraction for all computing devices in MegEngine. It represents a streaming computing resource that can execute operations asynchronously.

### Device Types

MegEngine supports several device types through the `CompNode::DeviceType` enum:

```cpp
enum class DeviceType {
    UNSPEC = 0,  // Automatically mapped to available device
    CUDA = 1,    // NVIDIA GPU
    CPU = 2,     // CPU
    CAMBRICON = 3, // Cambricon AI accelerator
    ROCM = 8,    // AMD GPU
    ATLAS = 9,   // Huawei Atlas
    MULTITHREAD = 11, // Multi-threaded CPU
    MAX_DEVICE_ID,
};
```

Source: [src/core/include/megbrain/comp_node.h:56-67]()

### Device Locator

Devices are identified by a `CompNode::Locator` which consists of:

1. `type`: The device type (CPU, GPU, etc.)
2. `device`: The device number (-1 means default)
3. `stream`: The stream number for parallel execution

Device locators can be specified using a string format:
- `"gpu0"`: GPU device 0, stream 0
- `"cpu1:2"`: CPU device 1, stream 2
- `"xpux"`: Any available device (x = unspecified)
- `"cpu:default"`: Default CPU implementation

```mermaid
classDiagram
    class CompNode {
        +DeviceType device_type()
        +Locator locator()
        +Locator locator_logical()
        +void* alloc_device(size_t)
        +void free_device(void*)
        +void* alloc_host(size_t)
        +void free_host(void*)
        +copy_to_device(void*, const void*, size_t)
        +copy_to_host(void*, const void*, size_t)
        +sync()
        +Event create_event()
    }
    
    class Locator {
        +DeviceType type
        +int device
        +int stream
        +to_string()
        +to_physical()
        +static parse(string)
    }
    
    class DeviceType {
        <<enumeration>>
        UNSPEC
        CUDA
        CPU
        CAMBRICON
        ROCM
        ATLAS
        MULTITHREAD
    }
    
    CompNode --> Locator: contains
    Locator --> DeviceType: uses
```

Source: 
- [src/core/include/megbrain/comp_node.h:96-166]()
- [src/core/impl/comp_node/comp_node.cpp:122-308]()

### Creating and Using CompNodes

CompNodes can be created using the `CompNode::load()` method:

```cpp
// Load a CompNode from a string identifier
CompNode cn = CompNode::load("gpu0");

// Access the default CPU node
CompNode cpu_default = CompNode::default_cpu();
```

All device operations are performed through the CompNode interface:

```cpp
// Allocate memory on device
void* device_ptr = cn.alloc_device(size);

// Copy data to device
cn.copy_to_device(device_ptr, host_ptr, size);

// Synchronize device
cn.sync();

// Free device memory
cn.free_device(device_ptr);
```

Source: [src/core/include/megbrain/comp_node.h:187-450]()

## CompNodeEnv

Every CompNode is associated with a `CompNodeEnv` that contains the necessary information to launch kernels or call libraries on a specific device. It has common fields for all CompNodes and device-specific fields.

```mermaid
classDiagram
    class CompNodeEnv {
        +Property property()
        +CompNode comp_node()
        +void activate()
        +CudaEnv cuda_env()
        +ROCmEnv rocm_env()
        +CnrtEnv cnrt_env()
        +AtlasEnv atlas_env()
        +CpuEnv cpu_env()
    }
    
    class Property {
        +DeviceType type
        +size_t mem_alignment
    }
    
    class CudaEnv {
        +int device
        +cudaStream_t stream
        +cudaDeviceProp device_prop
        +void activate()
    }
    
    class ROCmEnv {
        +int device
        +hipStream_t stream
        +hipDeviceProp_t device_prop
        +void activate()
    }
    
    class CpuEnv {
        +std::shared_ptr~CPUDispatcher~ dispatcher
        +dispatch(Task)
        +dispatch(MultiThreadingTask, size_t)
    }
    
    CompNodeEnv --> Property: contains
    CompNodeEnv --> CudaEnv: contains if CUDA
    CompNodeEnv --> ROCmEnv: contains if ROCm
    CompNodeEnv --> CpuEnv: contains if CPU
```

Source: [src/core/include/megbrain/comp_node_env.h:259-561]()

Key features of CompNodeEnv:
1. Device-specific environment structures (CudaEnv, ROCmEnv, etc.)
2. Activation methods to set the current device
3. User data storage for device-specific resources
4. Initialization and finalization logic for each device type

## Memory Management

Memory management is a critical part of the device abstraction system, providing efficient allocation, deallocation, and transfer of memory across different devices.

### Memory Allocation Hierarchy

```mermaid
graph TB
    subgraph "CompNode Interface"
        AllocDevice["alloc_device()"]
        FreeDevice["free_device()"]
        AllocHost["alloc_host()"]
        FreeHost["free_host()"]
    end
    
    subgraph "Memory Management"
        StreamMemAlloc["StreamMemAlloc"]
        DevMemAlloc["DevMemAlloc"]
        RawAllocator["RawAllocator"]
        SimpleCachingAlloc["SimpleCachingAlloc"]
    end
    
    subgraph "Device-Specific Allocators"
        CudaRawAllocator["CudaRawAllocator"]
        CpuRawAllocator["CpuRawAllocator"]
        CambriconRawAllocator["CambriconRawAllocator"]
        AtlasRawAllocator["AtlasRawAllocator"]
    end
    
    AllocDevice --> StreamMemAlloc
    FreeDevice --> StreamMemAlloc
    AllocHost --> SimpleCachingAlloc
    FreeHost --> SimpleCachingAlloc
    
    StreamMemAlloc --> DevMemAlloc
    DevMemAlloc --> RawAllocator
    
    RawAllocator --> CudaRawAllocator
    RawAllocator --> CpuRawAllocator
    RawAllocator --> CambriconRawAllocator
    RawAllocator --> AtlasRawAllocator
```

Source:
- [src/core/include/megbrain/comp_node/alloc.h:10-97]()
- [src/core/impl/comp_node/cuda/comp_node.cpp:54-136]()
- [src/core/impl/comp_node/cambricon/comp_node.cpp:38-66]()

### Memory Operations

CompNode provides several memory operations:

1. **Device Memory**:
   - `alloc_device(size_t size)`: Allocate memory on the device
   - `free_device(void* ptr)`: Free device memory

2. **Host Memory**:
   - `alloc_host(size_t size)`: Allocate pinned host memory
   - `free_host(void* ptr)`: Free host memory

3. **Memory Transfer**:
   - `copy_to_device(void* dst, const void* src, size_t size)`: Host to device
   - `copy_to_host(void* dst, const void* src, size_t size)`: Device to host
   - `peer_copy_to(CompNode dst, void* dst_ptr, const void* src_ptr, size_t size)`: Device to device

Source: [src/core/include/megbrain/comp_node.h:211-283]()

### Memory Pools

MegEngine uses memory pools to efficiently manage device memory:

1. `DevMemAlloc`: Device memory allocation with pooling
2. `StreamMemAlloc`: Per-stream memory allocation
3. `SimpleCachingAlloc`: Simple caching allocator for host memory

These pools reduce allocation overhead by reusing memory blocks instead of constantly allocating and freeing memory from the device.

Source: [src/core/impl/comp_node/mem_alloc/impl.h:16-117]()

## Synchronization

MegEngine provides several mechanisms for synchronization:

### Events

`CompNode::Event` allows for cross-device synchronization:

```cpp
// Create an event
auto event = cn.create_event();

// Record an event after operations are queued
event->record();

// Wait for the event to complete on the host
event->host_wait();

// Make another device wait for this event
other_cn.device_wait_event(*event);
```

Source: [src/core/include/megbrain/comp_node.h:351-357](), [src/core/include/megbrain/comp_node.h:718-790]()

### Synchronization Methods

1. `CompNode::sync()`: Block until all operations on the device are complete
2. `CompNode::sync_all()`: Synchronize all devices
3. `Event::host_wait()`: Wait for a specific event on the host
4. `CompNode::device_wait_event()`: Make a device wait for an event

Source: [src/core/include/megbrain/comp_node.h:359-370]()

## Python API

The device abstraction is exposed to Python through the `megengine.device` module.

### Device Selection and Management

```python
import megengine as mge
from megengine.device import get_default_device, set_default_device

# Get current default device
current_device = get_default_device()  # e.g., "xpux"

# Set default device
set_default_device("gpu0")

# Check device availability
is_cuda = mge.is_cuda_available()
is_rocm = mge.is_rocm_available()

# Get device count
gpu_count = mge.get_device_count("gpu")
```

Source: [imperative/python/megengine/device.py:126-144](), [imperative/python/megengine/device.py:89-123]()

### Memory Status

```python
from megengine.device import get_mem_status_bytes, get_allocated_memory, get_reserved_memory

# Get total and free memory on the device
total, free = get_mem_status_bytes("gpu0")

# Get memory used by tensors
used = get_allocated_memory("gpu0")

# Get memory managed by the allocator
reserved = get_reserved_memory("gpu0")
```

Source: [imperative/python/megengine/device.py:154-240]()

## Implementation Details

### Device Type Resolution

When a device is specified as "xpux" (unspecified), MegEngine resolves it to an available device type in the following order:
1. CUDA (if available)
2. ROCm (if available)
3. Cambricon (if available)
4. CPU (fallback)

Source: [src/core/impl/comp_node/comp_node.cpp:64-81]()

### Device-Specific Implementations

Each device type has its own implementation of the CompNode interface:

1. **CPU**: [src/core/impl/comp_node/cpu/comp_node.cpp]()
   - Single-threaded and multi-threaded execution
   - Task dispatching and thread management

2. **CUDA**: [src/core/impl/comp_node/cuda/comp_node.cpp]()
   - CUDA stream management
   - Peer memory access
   - CUDA event handling

3. **Cambricon**: [src/core/impl/comp_node/cambricon/comp_node.cpp]()
   - Cambricon Neural Network Runtime (CNRT) integration
   - Queue management
   - Memory management

4. **ROCm**: Integration with AMD's ROCm platform
5. **Atlas**: Integration with Huawei Atlas AI accelerators

Source:
- [src/core/impl/comp_node/comp_node.cpp:15-121]()
- [src/core/impl/comp_node/cuda/comp_node.cpp:155-225]()
- [src/core/impl/comp_node/cambricon/comp_node.cpp:90-123]()

### Asynchronous Initialization

Some device types (e.g., CUDA) initialize asynchronously for better performance:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant CN as "CompNode"
    participant CNE as "CompNodeEnv"
    participant Worker as "Worker Thread"
    participant Device as "Device API"
    
    User->>CN: CompNode::load("gpu0")
    CN->>CNE: init_cuda_async
    CNE->>Worker: Launch async init
    CNE-->>CN: Return CompNode immediately
    
    Worker->>Device: Initialize CUDA
    Worker->>Device: Create stream
    Worker->>Device: Set up context
    
    User->>CN: alloc_device()
    CN->>CNE: ensure_async_init_finished()
    CNE->>Worker: Wait for initialization
    Worker-->>CNE: Initialization complete
    CNE->>Device: Allocate memory
    Device-->>CN: Return allocated memory
```

Source: [src/core/include/megbrain/comp_node_env.h:588-604](), [src/core/impl/comp_node_env.cpp:167-223]()

## Error Handling

MegEngine provides device-specific error handling:

1. `CudaError`: CUDA-specific errors
2. `ROCmError`: ROCm-specific errors
3. `CnrtError`: Cambricon-specific errors
4. `AtlasError`: Atlas-specific errors

These errors include additional device-specific information to help with debugging.

Source: [src/core/include/megbrain/exception.h:114-168](), [src/core/impl/exception.cpp:37-116]()

## Conclusion

The Device Abstraction system in MegEngine provides a unified interface for working with diverse computing hardware. It enables writing device-agnostic code that can run efficiently on CPUs, GPUs, and specialized AI accelerators while handling the complexities of memory management, synchronization, and device-specific optimizations.

This foundation lets MegEngine support a wide range of hardware platforms while maintaining a consistent API for users, which is critical for flexibility in both development and deployment environments.

Sources:
- [src/core/include/megbrain/comp_node.h]()
- [src/core/include/megbrain/comp_node_env.h]()
- [src/core/impl/comp_node/comp_node.cpp]()
- [imperative/python/megengine/device.py]()

---

# Page: CompNode System

# CompNode System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/__init__.py](imperative/python/megengine/__init__.py)
- [imperative/python/megengine/device.py](imperative/python/megengine/device.py)
- [imperative/python/src/common.cpp](imperative/python/src/common.cpp)
- [imperative/python/test/conftest.py](imperative/python/test/conftest.py)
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
- [src/plugin/test/opr_io_dump.cpp](src/plugin/test/opr_io_dump.cpp)

</details>



The CompNode (Computing Node) system is a core abstraction in MegEngine that represents computing resources like CPU threads or GPU streams. It provides a unified interface for executing operations across different hardware devices, managing memory allocation/deallocation, and handling synchronization between operations. Understanding the CompNode system is essential for developers working with MegEngine's low-level infrastructure or optimizing their applications for specific hardware.

## Architecture Overview

The CompNode system is designed with a layered architecture to provide hardware abstraction while enabling device-specific optimizations.

```mermaid
graph TD
    CN["CompNode"]
    L["Locator"]
    IB["ImplBase"]
    I["Impl"]
    CNE["CompNodeEnv"]
    P["Property"]
    CE["CudaEnv"]
    RE["ROCmEnv"]
    CnE["CnrtEnv"]
    CPE["CpuEnv"]
    AE["AtlasEnv"]
    CUDA["CudaCompNodeImpl"]
    CPU["CpuCompNodeImpl"]
    CAMB["CambriconCompNodeImpl"]
    ROCM["ROCmCompNodeImpl"]
    ATLAS["AtlasCompNodeImpl"]
    
    CN -- "contains" --> IB
    CN -- "uses" --> L
    IB <-- "inherits" --> I
    I -- "has" --> CNE
    
    CNE -- "has" --> P
    CNE -- "has" --> CE
    CNE -- "has" --> RE
    CNE -- "has" --> CnE
    CNE -- "has" --> CPE
    CNE -- "has" --> AE
    
    I <-- "inherits" --> CUDA
    I <-- "inherits" --> CPU
    I <-- "inherits" --> CAMB
    I <-- "inherits" --> ROCM
    I <-- "inherits" --> ATLAS
    
    CUDA -- "uses" --> CE
    CPU -- "uses" --> CPE
    CAMB -- "uses" --> CnE
    ROCM -- "uses" --> RE
    ATLAS -- "uses" --> AE
```

Sources: [src/core/include/megbrain/comp_node.h:52-712](), [src/core/include/megbrain/comp_node_env.h:245-665]()

### Key Components

- **CompNode**: Main user-facing class that provides the public API for device operations
- **Locator**: Identifies a specific computing resource with device type, number, and stream
- **ImplBase/Impl**: Implementation classes that handle the hardware-specific operations
- **CompNodeEnv**: Contains environment information needed for each device type
- **Device-specific environments**: Specialized environment settings for each hardware type

## Device Types

CompNode supports various hardware through different device types:

```mermaid
graph TD
    DT["DeviceType"]
    UNSPEC["UNSPEC (0) - Mapped to available device"]
    CUDA["CUDA (1) - NVIDIA GPU"]
    CPU["CPU (2) - CPU threads"]
    CAMBRICON["CAMBRICON (3) - Cambricon MLU"]
    ROCM["ROCM (8) - AMD GPU"]
    ATLAS["ATLAS (9) - Huawei Ascend"]
    MULTITHREAD["MULTITHREAD (11) - Multi-threaded CPU"]
    
    DT --> UNSPEC
    DT --> CUDA
    DT --> CPU
    DT --> CAMBRICON
    DT --> ROCM
    DT --> ATLAS
    DT --> MULTITHREAD
```

Sources: [src/core/include/megbrain/comp_node.h:56-67](), [src/core/impl/comp_node/comp_node.cpp:64-82]()

## Device Identification and Parsing

### CompNode Locator

The Locator struct is used to identify a specific computing resource:

```mermaid
classDiagram
    class Locator {
        +DeviceType type
        +int device
        +int stream/nr_threads
        +static parse(string id) : Locator
        +to_physical() : Locator
        +to_string() : string
    }
```

Each Locator has:
- **type**: Device type (CUDA, CPU, etc.)
- **device**: Device number (-1 means default, DEVICE_CPU_DEFAULT means CPU "default" mode)
- **stream**: Stream number (for GPU), or thread count (for MULTITHREAD)

Sources: [src/core/include/megbrain/comp_node.h:96-166](), [src/core/impl/comp_node/comp_node.cpp:122-308]()

### Locator Parsing

The system supports a string-based format for identifying devices:

```
<device_type><device_number>[:<stream_number>]
```

Examples:
- `gpu0` - CUDA device 0, stream 0
- `cpu1:2` - CPU device 1, stream 2
- `xpux` - Any available device (UNSPEC)
- `cpu:default` - Default CPU (executes in caller thread)
- `multithread4:0` - Multi-threaded execution with 4 threads

The Locator can be logical or physical. A logical Locator comes directly from parsing a string, while a physical Locator is obtained by calling `to_physical()` on a logical Locator (resolving UNSPEC, applying device mapping).

Sources: [src/core/impl/comp_node/comp_node.cpp:122-283]()

## Memory Management

CompNode provides a comprehensive memory management system for allocating, deallocating, and transferring memory across different devices.

```mermaid
sequenceDiagram
    participant App as Application
    participant CN as CompNode
    participant Impl as CompNodeImpl
    participant Alloc as MemoryAllocator
    participant Dev as Device
    
    App->>CN: alloc_device(size)
    CN->>Impl: alloc_device(size)
    Impl->>Alloc: alloc(size)
    Alloc->>Dev: Allocate Memory
    Dev-->>Alloc: Return Pointer
    Alloc-->>Impl: Return Pointer
    Impl-->>CN: Return Pointer
    CN-->>App: Return Pointer
    
    App->>CN: free_device(ptr)
    CN->>Impl: free_device(ptr)
    Impl->>Alloc: free(ptr)
    Alloc->>Dev: Free Memory
```

### Key Memory Operations

- **alloc_device/free_device**: Allocate/free device memory
- **alloc_host/free_host**: Allocate/free pinned host memory associated with a device
- **copy_to_host/copy_to_device**: Copy data between device and host
- **peer_copy_to**: Copy data directly between different devices

Memory allocation is synchronous with the host (immediate), while deallocation is asynchronous (allowing in-flight operations to complete).

Sources: [src/core/include/megbrain/comp_node.h:211-347](), [src/core/impl/comp_node/mem_alloc/impl.h:98-259](), [src/core/impl/comp_node/cuda/comp_node.cpp:206-225](), [src/core/impl/comp_node/cpu/comp_node.cpp:278-296]()

### Memory Allocation System

The memory allocation system uses a hierarchy of components:

```mermaid
classDiagram
    class MemAllocBase {
        +get_name() : string
        +get_free_memory() : FreeMemStat
        +get_used_memory() : size_t
    }
    
    class RawAllocator {
        +alloc(size_t size) : void*
        +free(void* addr) : void
        +get_mem_info(size_t& free, size_t& tot) : void
    }
    
    class DeviceRuntimePolicy {
        +device_type() : DeviceType
        +set_device(int device) : void
        +device_synchronize(int device) : void
    }
    
    class DevMemAlloc {
        +PreAllocConfig
        +alloc(size_t size) : void*
        +free(void* ptr) : void
        +add_stream(void* stream) : StreamMemAlloc*
    }
    
    class StreamMemAlloc {
        +alloc(size_t size) : void*
        +free(void* ptr) : void
    }
    
    MemAllocBase <|-- DevMemAlloc
    MemAllocBase <|-- StreamMemAlloc
    DevMemAlloc -- RawAllocator
    DevMemAlloc -- DeviceRuntimePolicy
```

- **RawAllocator**: Handles direct memory allocation on a device
- **DeviceRuntimePolicy**: Manages device selection and synchronization
- **DevMemAlloc**: Device-level allocator that manages memory for all streams
- **StreamMemAlloc**: Stream-level allocator for a specific stream

Sources: [src/core/include/megbrain/comp_node/alloc.h:10-349](), [src/core/impl/comp_node/mem_alloc/impl.h:16-259]()

## Synchronization

CompNode provides synchronization mechanisms to coordinate operations between the host and devices.

```mermaid
sequenceDiagram
    participant App as Application
    participant CN as CompNode
    participant Ev as Event
    participant Impl as CompNodeImpl
    participant Dev as Device
    
    App->>CN: create_event()
    CN->>Impl: create_event()
    Impl-->>CN: Return Event
    CN-->>App: Return Event
    
    App->>Ev: record()
    Ev->>Impl: record()
    Impl->>Dev: Record Event
    
    App->>Ev: wait()
    Ev->>Impl: host_wait()
    Impl->>Dev: Wait for Event
    Dev-->>Impl: Event Completed
    Impl-->>Ev: Return
    Ev-->>App: Return
    
    App->>CN: sync()
    CN->>Impl: sync()
    Impl->>Dev: Synchronize
    Dev-->>Impl: Synchronized
    Impl-->>CN: Return
    CN-->>App: Return
```

### Event System

Events allow for more fine-grained synchronization:

```mermaid
classDiagram
    class Event {
        +record() : void
        +finished() : bool
        +host_wait() : void
        +elapsed_time_until(Event& end) : double
    }
```

- **record()**: Record an event on the device
- **finished()**: Check if an event has completed
- **host_wait()**: Block the host thread until the event completes
- **device_wait_event()**: Block the device until another event completes

Sources: [src/core/include/megbrain/comp_node.h:349-370](), [src/core/include/megbrain/comp_node.h:713-875](), [src/core/impl/comp_node/cuda/comp_node.cpp:584-747]()

## Device-Specific Implementations

Each device type has a specialized implementation that inherits from the `CompNode::Impl` class.

```mermaid
classDiagram
    class ImplBase {
        +alloc_device(size_t size) : void*
        +free_device(void* ptr) : void
        +alloc_host(size_t size) : void*
        +free_host(void* ptr) : void
        +copy_to_host/device() : void
        +sync() : void
        +create_event() : Event*
    }
    
    class Impl {
        +env() : CompNodeEnv&
    }
    
    class CudaCompNodeImpl {
        -CudaEnv m_cuda_env
        -MemAllocator* m_mem_alloc
    }
    
    class CpuCompNodeImpl {
        -CpuEnv m_cpu_env
        -Dispatcher* m_dispatcher
    }
    
    ImplBase <|-- Impl
    Impl <|-- CudaCompNodeImpl
    Impl <|-- CpuCompNodeImpl
    Impl <|-- CambriconCompNodeImpl
    Impl <|-- ROCmCompNodeImpl
    Impl <|-- AtlasCompNodeImpl
```

### Implementation Details by Device Type

#### CUDA Implementation
- Uses CUDA streams for parallel execution
- Handles GPU memory allocation via cudaMalloc/cudaFree
- Manages peer memory access between GPUs
- Implements synchronization using CUDA events

Sources: [src/core/impl/comp_node/cuda/comp_node.cpp:156-1182](), [src/core/impl/comp_node_env.cpp:167-224]()

#### CPU Implementation
- Provides multiple execution modes:
  - Default mode (executes in caller thread)
  - Worker queue mode (executes in dedicated worker threads)
  - Multi-thread mode (executes with thread pool parallelism)
- Handles CPU memory allocation with aligned memory

Sources: [src/core/impl/comp_node/cpu/comp_node.cpp:23-913]()

#### Other Implementations
- Cambricon: For MLU accelerators
- ROCm: For AMD GPUs
- Atlas: For Huawei Ascend AI processors

Sources: [src/core/impl/comp_node/cambricon/comp_node.cpp:90-617](), [src/core/impl/comp_node/atlas/comp_node.h:6-15]()

## Advanced Features

### CompNode Sequence Recorder

CompNode supports recording and replaying sequences of operations:

```mermaid
classDiagram
    class CompNodeSeqRecorder {
        +enter_fake_exec(CompNode) : void
        +exit_fake_exec(CompNode) : void
        +stop(CompNode) : void
        +replay() : void
    }
```

This is useful for capturing a compute sequence and replaying it later with different inputs, enabling optimization opportunities.

Sources: [src/core/include/megbrain/comp_node.h:692-712](), [src/core/impl/comp_node/cpu/comp_node.cpp:88-235]()

### MemNode

MemNode represents a memory region that can be accessed directly by CompNodes:

```mermaid
classDiagram
    class MemNode {
        -void* m_id
        +operator==(MemNode) : bool
        +operator!=(MemNode) : bool
        +operator bool() : bool
    }
```

CompNodes with the same MemNode can directly access each other's memory.

Sources: [src/core/include/megbrain/comp_node.h:31-44]()

### User Data Storage

CompNodeEnv provides facilities for storing user-defined data:

```cpp
// Get or create user data of type T
template <typename T, typename Maker>
T& get_user_data(Maker&& maker) const;

// Check if user data exists
template <typename T>
bool has_user_data() const;
```

This is used internally for storing device-specific handles like MegDNNHandle.

Sources: [src/core/include/megbrain/comp_node_env.h:273-297](), [src/core/impl/comp_node_env.cpp:34-144]()

## CompNode Creation and Usage

### Loading CompNodes

```mermaid
sequenceDiagram
    participant App as User Code
    participant CN as CompNode
    participant L as Locator
    participant Pool as CompNode Pool
    
    App->>CN: load("gpu0")
    CN->>L: parse("gpu0")
    L->>L: to_physical()
    L-->>CN: Physical Locator
    CN->>Pool: Get or create implementation
    Pool-->>CN: CompNode implementation
    CN-->>App: Return CompNode
```

CompNodes can be created using string identifiers:

```python
# Load GPU device 0
gpu_node = CompNode.load("gpu0")

# Load CPU device 1
cpu_node = CompNode.load("cpu1")

# Load any available device (prefers GPU)
xpu_node = CompNode.load("xpux")

# Load default CPU (executes in caller thread)
default_cpu = CompNode.load("cpu:default")

# Load multi-threaded executor with 4 threads
mt_node = CompNode.load("multithread4:0")
```

The system caches CompNode instances, so calling `load()` with the same identifier returns the same instance.

Sources: [src/core/include/megbrain/comp_node.h:198-209](), [src/core/impl/comp_node/comp_node.cpp:407-426](), [imperative/python/megengine/device.py:126-151]()

### Memory Operations

```python
# Allocate device memory
ptr = node.alloc_device(1024)  # 1KB

# Copy data
node.copy_to_device(device_ptr, host_ptr, size)
node.copy_to_host(host_ptr, device_ptr, size)

# Free memory
node.free_device(ptr)
```

Sources: [src/core/include/megbrain/comp_node.h:211-284](), [imperative/python/megengine/device.py:187-264]()

## Implementation Details

### Memory Management Strategies

1. **Memory Pooling**: CompNode implementations typically use memory pools to reduce the overhead of frequent allocations/deallocations
2. **Stream-Specific Allocation**: Memory is managed at both device and stream levels
3. **Asynchronous Deallocation**: Memory is freed asynchronously to allow in-flight operations to complete

Sources: [src/core/impl/comp_node/mem_alloc/impl.cpp:49-517]()

### Synchronization Implementation

- **CUDA**: Uses CUDA events and stream synchronization
- **CPU**: Uses thread coordination and condition variables
- **Other devices**: Use device-specific synchronization mechanisms

Sources: [src/core/impl/comp_node/cuda/comp_node.cpp:584-747](), [src/core/impl/comp_node/cpu/comp_node.cpp:500-586]()

## Example: Tensor Operation Flow

When a tensor operation is executed in MegEngine, the CompNode system plays a crucial role:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Tensor as Tensor Operation
    participant CN as CompNode
    participant Dev as Device Kernel
    
    User->>Tensor: Execute operation
    Tensor->>CN: Get implementation for device
    CN->>CN: Activate environment
    CN->>Dev: Launch kernel with appropriate parameters
    Dev-->>CN: Return control (possibly asynchronously)
    CN-->>Tensor: Operation submitted
    Tensor-->>User: Return result tensor (computation may still be running)
    
    opt Explicit Synchronization
        User->>CN: sync()
        CN->>Dev: Wait for all operations to complete
        Dev-->>CN: All operations completed
        CN-->>User: Return control
    end
```

This execution model allows for asynchronous operation that hides latency and improves throughput.

Sources: [src/core/impl/tensor.cpp:16-87]()

## Summary

The CompNode system is a crucial component of MegEngine that provides hardware abstraction while enabling optimized performance. Its key features include:

1. Supporting multiple device types (CPU, CUDA GPU, ROCm GPU, etc.)
2. Efficient memory management with pooling and asynchronous deallocation
3. Synchronization primitives for coordinating operations
4. Device-specific optimizations for maximum performance
5. A common API for consistent usage across different hardware

Understanding the CompNode system is essential for developers optimizing MegEngine applications for specific hardware or extending the framework to support new devices.

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/__init__.py](imperative/python/megengine/__init__.py)
- [imperative/python/megengine/device.py](imperative/python/megengine/device.py)
- [imperative/python/megengine/dtr/dtr.py](imperative/python/megengine/dtr/dtr.py)
- [imperative/python/megengine/utils/profiler.py](imperative/python/megengine/utils/profiler.py)
- [imperative/python/src/common.cpp](imperative/python/src/common.cpp)
- [imperative/python/test/conftest.py](imperative/python/test/conftest.py)
- [imperative/python/test/integration/test_dtr.py](imperative/python/test/integration/test_dtr.py)
- [imperative/python/test/integration/test_grad_detach.py](imperative/python/test/integration/test_grad_detach.py)
- [imperative/python/test/unit/core/test_interpreter.py](imperative/python/test/unit/core/test_interpreter.py)
- [imperative/src/impl/interpreter/commands.h](imperative/src/impl/interpreter/commands.h)
- [imperative/src/impl/interpreter/interpreter_impl.cpp](imperative/src/impl/interpreter/interpreter_impl.cpp)
- [imperative/src/impl/interpreter/interpreter_impl.h](imperative/src/impl/interpreter/interpreter_impl.h)
- [imperative/src/impl/interpreter/option_manager.h](imperative/src/impl/interpreter/option_manager.h)
- [imperative/src/impl/interpreter/tensor_info.h](imperative/src/impl/interpreter/tensor_info.h)
- [imperative/src/impl/profiler.cpp](imperative/src/impl/profiler.cpp)
- [imperative/src/impl/profiler/chrome_timeline.cpp](imperative/src/impl/profiler/chrome_timeline.cpp)
- [imperative/src/impl/profiler/events.h](imperative/src/impl/profiler/events.h)
- [imperative/src/impl/profiler/formats.h](imperative/src/impl/profiler/formats.h)
- [imperative/src/impl/profiler/memory_chunk.cpp](imperative/src/impl/profiler/memory_chunk.cpp)
- [imperative/src/impl/profiler/states.h](imperative/src/impl/profiler/states.h)
- [imperative/src/include/megbrain/imperative/interpreter.h](imperative/src/include/megbrain/imperative/interpreter.h)
- [imperative/src/include/megbrain/imperative/profiler.h](imperative/src/include/megbrain/imperative/profiler.h)
- [imperative/src/include/megbrain/imperative/utils/to_string.h](imperative/src/include/megbrain/imperative/utils/to_string.h)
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
- [src/plugin/test/opr_io_dump.cpp](src/plugin/test/opr_io_dump.cpp)

</details>



## Purpose and Scope

This document explains how MegEngine manages memory allocation, deallocation, and optimization across different compute devices (CPU, GPU, ROCM, Cambricon, Atlas). It covers the memory management architecture, device-specific allocators, memory pooling strategies, and advanced optimization techniques like Dynamic Tensor Release (DTR).

For information about the broader device abstraction system that underpins memory management, see [CompNode System](#4.1).

## Memory Management Architecture

MegEngine employs a comprehensive memory management system that provides a unified interface while accommodating device-specific implementations:

```mermaid
flowchart TB
    UserCode["User Code"] --> TensorAPI["Tensor API"]
    TensorAPI --> CompNodeInterface["CompNode Interface"]
    CompNodeInterface --> DeviceAllocators["Device-Specific Allocators"]
    CompNodeInterface --> MemoryPools["Memory Pools & Caching"]
    CompNodeInterface --> DTR["Dynamic Tensor Release (DTR)"]
    
    DeviceAllocators --> CPUMem["CPU Memory Allocator"]
    DeviceAllocators --> CUDAMem["CUDA Memory Allocator"]
    DeviceAllocators --> ROCmMem["ROCm Memory Allocator"]
    DeviceAllocators --> CambriconMem["Cambricon Memory Allocator"]
    DeviceAllocators --> AtlasMem["Atlas Memory Allocator"]
    
    CPUMem --> SystemAlloc["System Allocator (malloc/free)"]
    CUDAMem --> CUDAAlloc["CUDA API (cudaMalloc/cudaFree)"]
    ROCmMem --> HIPAlloc["HIP API (hipMalloc/hipFree)"]
    CambriconMem --> CNRTAlloc["CNRT API (cnrtMalloc/cnrtFree)"]
    AtlasMem --> ACLAlloc["ACL API (aclrtMalloc/aclrtFree)"]
```

Sources: [src/core/include/megbrain/comp_node.h](), [src/core/impl/comp_node/comp_node.cpp](), [src/core/impl/comp_node/cuda/comp_node.cpp](), [src/core/impl/comp_node/cambricon/comp_node.cpp]()

## CompNode Memory Interface

The `CompNode` class provides a unified interface for memory management across different devices:

```mermaid
classDiagram
    class CompNode {
        +void* alloc_device(size_t size)
        +void free_device(void* ptr)
        +void* alloc_host(size_t size)
        +void free_host(void* ptr)
        +void copy_to_host(void* host_ptr, const void* device_ptr, size_t size)
        +void copy_to_device(void* device_ptr, const void* host_ptr, size_t size)
        +void peer_copy_to(CompNode dest_node, void* dest, const void* src, size_t size)
        +size_t get_mem_addr_alignment()
        +std::pair<size_t, size_t> get_mem_status_bytes()
        +size_t get_reserved_memory()
        +size_t get_allocated_memory()
        +void reset_max_memory_stats()
    }
```

### Memory Allocation and Deallocation

Memory allocation on devices is handled through these primary methods:

1. **Device Memory Operations**:
   - `alloc_device(size_t size)`: Allocates memory on the computing device
   - `free_device(void* ptr)`: Frees memory on the computing device

2. **Host Memory Operations**:
   - `alloc_host(size_t size)`: Allocates host memory optimized for device transfer
   - `free_host(void* ptr)`: Frees host memory

Key implementation detail: Device memory allocation is synchronous (immediately available for use), but deallocation is asynchronous (allowing ongoing operations to complete).

Sources: [src/core/include/megbrain/comp_node.h:212-246](), [src/core/impl/comp_node/cuda/comp_node.cpp:206-213]()

### Memory Transfer Operations

Memory transfers between host and device or between devices are handled by:

- `copy_to_host(void* host_ptr, const void* device_ptr, size_t size)`
- `copy_to_device(void* device_ptr, const void* host_ptr, size_t size)`
- `peer_copy_to(CompNode dest_node, void* dest, const void* src, size_t size)`

These operations are typically asynchronous with respect to the host thread and run on the device's compute stream.

Sources: [src/core/include/megbrain/comp_node.h:242-281]()

## Device-Specific Memory Allocators

MegEngine implements device-specific allocators for different hardware:

### CPU Memory Allocator

CPU memory is allocated using aligned memory allocation functions:

```cpp
void* CompNodeBaseImpl::mgb_aligned_alloc(size_t size) {
    auto alignment = get_mem_addr_alignment();
#ifdef WIN32
    return _aligned_malloc(size, alignment);
#elif defined(__ANDROID__) || defined(ANDROID) || defined(__OHOS__)
    return memalign(alignment, size);
#else
    void* ptr = nullptr;
    auto err = posix_memalign(&ptr, alignment, size);
    mgb_assert(!err, "failed to malloc %zubytes with align %zu", size, alignment);
    return ptr;
#endif
}
```

Sources: [src/core/impl/comp_node/cpu/comp_node.cpp:256-276]()

### CUDA Memory Allocator

CUDA memory is managed through the CUDA API:

```cpp
void* CudaRawAllocator::alloc(size_t size) {
    void* addr;
    cudaError_t cuda_error = cudaMalloc(&addr, size);
    if (cuda_error == cudaSuccess) {
        mgb_assert(addr);
        return addr;
    }
    // Error handling...
}

void CudaRawAllocator::free(void* ptr) {
    cudaError_t cuda_error = cudaFree(ptr);
    // Error handling...
}
```

Sources: [src/core/impl/comp_node/cuda/comp_node.cpp:54-95]()

### Other Device Allocators

Similar implementations exist for other device types:

- **ROCm**: Uses `hipMalloc`/`hipFree`
- **Cambricon**: Uses `cnrtMalloc`/`cnrtFree`
- **Atlas**: Uses Atlas-specific memory management APIs

Sources: [src/core/impl/comp_node/cambricon/comp_node.cpp:39-69]()

## Memory Pooling and Caching

MegEngine implements sophisticated memory pooling to reduce allocation overhead:

```mermaid
flowchart TB
    Request["Memory Request"] --> CheckPool["Check Memory Pool"]
    CheckPool -->|"Suitable block found"| ReuseFree["Reuse Free Block"]
    CheckPool -->|"No suitable block"| AllocateNew["Allocate New Block"]
    ReuseFree --> ReturnPointer["Return Memory Pointer"]
    AllocateNew --> ReturnPointer
    
    FreeRequest["Free Request"] --> AddToPool["Add Block to Free Pool"]
    AddToPool --> Coalesce["Coalesce Adjacent Blocks"]
    
    subgraph "Memory Pool Management"
        direction LR
        FreeBlocks["Free Blocks by Size"]
        FreeBlocksByAddr["Free Blocks by Address"]
        AllocatedBlocks["Allocated Blocks"]
    end
```

### Key Components

1. **Memory Block Management**:
   - Free blocks are tracked by both size and address
   - Allocated blocks are tracked for later reuse
   - Adjacent free blocks are coalesced to prevent fragmentation

2. **Allocation Strategy**:
   - Best-fit allocation tries to find the smallest suitable free block
   - If no suitable block exists, a new block is allocated from the device

3. **Growth Strategy**:
   - Memory allocations can grow based on configurable parameters
   - Helps reduce frequent allocations and deallocations

Sources: [src/core/impl/comp_node/mem_alloc/impl.cpp](), [src/core/include/megbrain/comp_node/alloc.h]()

## Dynamic Tensor Release (DTR)

Dynamic Tensor Release is an advanced memory optimization technique that dynamically evicts tensor data when memory pressure is high and recomputes it when needed:

```mermaid
flowchart TB
    MemoryPressure["Memory Pressure Detected"] --> FindCandidates["Find Eviction Candidates"]
    FindCandidates --> EvaluateTensors["Evaluate Tensors for Eviction"]
    EvaluateTensors --> SelectBest["Select Best Tensor to Evict"]
    SelectBest --> EvictTensor["Evict Tensor Data"]
    EvictTensor --> TrackComputePath["Track Computation Path"]
    
    NeedEvictedTensor["Need Evicted Tensor"] --> CheckStatus["Check if Tensor is Evicted"]
    CheckStatus -->|"Yes"| RecomputeTensor["Recompute Tensor"]
    CheckStatus -->|"No"| UseTensor["Use Tensor Data"]
    
    RecomputeTensor --> RestoreInputs["Restore Evicted Inputs if Needed"]
    RestoreInputs --> ReapplyOp["Re-apply Original Operation"]
    ReapplyOp --> UseTensor
```

### Implementation Details

The DTR system is implemented in the `DynamicSublinear` struct within the `ChannelImpl` class:

```cpp
struct DynamicSublinear {
    // Find an available tensor with the largest evaluation function
    TensorInfo* find_best_tensor(bool);
    
    // Estimate the cost of recomputing tensor
    double estimate_neighbor_cost(TensorInfo* ptr);
    
    // Update the last used time of the tensor
    void update_used_time(TensorInfo* ptr);
    
    // Update DSU after recomputing tensor
    void update_dsu_after_recompute(TensorInfo* ptr);
    
    // Update DSU after evicting tensor
    void update_dsu_after_evict(TensorInfo* ptr);
    
    // Tensors that may be evicted
    SmallVector<TensorInfo*> candidates;
    
    // Operators that cannot be re-computed
    std::vector<std::string> op_blacklist;
};
```

Key features:

1. **Candidate Selection**:
   - Tracks tensors that are candidates for eviction
   - Prioritizes based on eviction cost/benefit analysis
   - Uses a DSU (Disjoint Set Union) to track groups of related tensors

2. **Automatic Recomputation**:
   - When an evicted tensor is needed, it's automatically recomputed
   - Recomputation uses the original operation and inputs
   - May trigger recursive recomputation if inputs were also evicted

3. **Operation Blacklist**:
   - Some operations can't be recomputed (e.g., random generators, inplace operations)
   - These operations are blacklisted from DTR

Sources: [imperative/src/impl/interpreter/interpreter_impl.h:204-307](), [imperative/src/impl/interpreter/interpreter_impl.cpp:785-1035]()

## Memory Configuration

### Preallocation Configuration

```python
def set_prealloc_config(
    alignment: int = 1,
    min_req: int = 32 * 1024 * 1024,  # 32MB
    max_overhead: int = 0,
    growth_factor = 2.0,
    device_type = DeviceType.CUDA
):
    """Specifies how to pre-allocate from raw device allocator.
    
    Args:
        alignment: specifies the alignment in bytes.
        min_req: min request size in bytes.
        max_overhead: max overhead above required size in bytes.
        growth_factor: request size / cur allocated
        device_type: the device type
    """
```

This function configures how memory is pre-allocated from the raw device allocator, controlling memory growth behavior.

Sources: [imperative/python/megengine/device.py:260-283]()

### DTR Configuration

DTR can be configured through runtime options:

| Option | Description |
|--------|-------------|
| `enable_dtr_auto_drop` | Enable/disable DTR feature |
| `dtr_evictee_minimum_size` | Minimum size for tensors to be considered for eviction |
| `dtr_eviction_threshold` | Memory usage threshold that triggers eviction |
| `enable_dtr_sqrt_sampling` | Enable sqrt sampling for tensor selection |

Sources: [imperative/src/impl/interpreter/interpreter_impl.cpp:583-618]()

## Memory Monitoring and Debugging

MegEngine provides tools to monitor memory usage:

### Memory Usage Statistics

```python
# Get current memory occupied by tensors
used_mem = megengine.get_allocated_memory()

# Get total memory managed by the allocator
reserved_mem = megengine.get_reserved_memory()

# Get maximum memory occupied by tensors
max_used = megengine.get_max_allocated_memory()

# Get maximum memory reserved
max_reserved = megengine.get_max_reserved_memory()

# Reset max memory statistics
megengine.reset_max_memory_stats()
```

Sources: [imperative/python/megengine/device.py:188-240]()

### Memory Defragmentation

```python
# Try to return free memory chunks to the operating system
megengine.coalesce_free_memory()
```

This function tries to coalesce adjacent free memory blocks and return them to the operating system.

Sources: [imperative/python/megengine/device.py:291-304]()

## Synchronization and Error Handling

Since memory operations can be asynchronous, proper synchronization is important:

1. `sync()`: Synchronizes the device, ensuring all operations are complete
2. `check_async_error()`: Checks for asynchronous errors on the device
3. Memory allocation includes error handling and reporting

Sources: [src/core/include/megbrain/comp_node.h:360-365](), [src/core/impl/comp_node/cuda/comp_node.cpp:82-95]()

## Memory Management in Profiling

MegEngine includes profiling capabilities for memory operations:

1. Memory allocation/deallocation events are recorded
2. Tensor creation and destruction events are tracked
3. Device memory usage statistics are captured

Memory profiling is integrated with the wider profiling system to provide insights into memory usage patterns.

Sources: [imperative/src/impl/profiler.cpp](), [imperative/src/impl/profiler/chrome_timeline.cpp]()

---

# Page: Optimization

# Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dnn/include/megdnn/oprs/linalg.h](dnn/include/megdnn/oprs/linalg.h)
- [dnn/src/common/dot.cpp](dnn/src/common/dot.cpp)
- [src/gopt/impl/folding_conv_dimshuffle.cpp](src/gopt/impl/folding_conv_dimshuffle.cpp)
- [src/gopt/impl/framework.cpp](src/gopt/impl/framework.cpp)
- [src/gopt/impl/inference.cpp](src/gopt/impl/inference.cpp)
- [src/gopt/impl/padding_channel.cpp](src/gopt/impl/padding_channel.cpp)
- [src/gopt/impl/tensor_reformat.cpp](src/gopt/impl/tensor_reformat.cpp)
- [src/gopt/include/megbrain/gopt/framework.h](src/gopt/include/megbrain/gopt/framework.h)
- [src/gopt/include/megbrain/gopt/inference.h](src/gopt/include/megbrain/gopt/inference.h)
- [src/gopt/test/inference.cpp](src/gopt/test/inference.cpp)
- [src/gopt/test/padding_channel.cpp](src/gopt/test/padding_channel.cpp)
- [src/opr/impl/blas.cpp](src/opr/impl/blas.cpp)
- [src/opr/impl/blas.oprdecl](src/opr/impl/blas.oprdecl)
- [src/opr/impl/blas.sereg.h](src/opr/impl/blas.sereg.h)
- [src/opr/impl/dnn/convolution.cpp](src/opr/impl/dnn/convolution.cpp)
- [src/opr/impl/internal/megdnn_opr_wrapper.inl](src/opr/impl/internal/megdnn_opr_wrapper.inl)
- [src/opr/impl/internal/megdnn_opr_wrapper_megdnn_opr_meth_invoker_impl.inl](src/opr/impl/internal/megdnn_opr_wrapper_megdnn_opr_meth_invoker_impl.inl)
- [src/opr/impl/search_policy/algo_chooser.cpp](src/opr/impl/search_policy/algo_chooser.cpp)
- [src/opr/impl/search_policy/workspace_need_limit_getter.inl](src/opr/impl/search_policy/workspace_need_limit_getter.inl)
- [src/opr/include/megbrain/opr/blas.h](src/opr/include/megbrain/opr/blas.h)
- [src/opr/include/megbrain/opr/dnn/convolution.h](src/opr/include/megbrain/opr/dnn/convolution.h)
- [src/opr/include/megbrain/opr/search_policy/algo_chooser.h](src/opr/include/megbrain/opr/search_policy/algo_chooser.h)
- [src/opr/test/algo_chooser.cpp](src/opr/test/algo_chooser.cpp)
- [src/opr/test/blas.cpp](src/opr/test/blas.cpp)
- [src/opr/test/dnn/convolution.cpp](src/opr/test/dnn/convolution.cpp)
- [test/src/helper.cpp](test/src/helper.cpp)
- [test/src/include/megbrain/test/helper.h](test/src/include/megbrain/test/helper.h)

</details>



This page provides a comprehensive overview of MegEngine's optimization system, focusing on how computational graphs are transformed to enhance performance across different hardware platforms. The document covers the architecture of the optimization framework, available optimization passes, algorithm selection mechanisms, and specialized techniques for inference acceleration.

For implementation details of distributed training optimizations, see [Distributed Training](#6). For JIT compilation and tracing, which involve their own optimization techniques, see [JIT and Tracing](#7).

## Graph Optimization Framework

MegEngine's optimization system is built around a flexible graph transformation framework that allows various optimization techniques to be applied as passes over the computational graph.

```mermaid
flowchart TB
    subgraph "Optimization Framework"
        GraphOptimizer["GraphOptimizer<br>Manages optimization process"]
        Pass["Pass<br>Base class for all optimization passes"]
        OptState["OptState<br>Maintains state during optimization"]
        SubGraph["SubGraph<br>Represents graph being optimized"]
        Rewriter["SubGraph::Rewriter<br>Handles var replacements"]
    end

    User["User Model<br>(SymbolVarArray)"] --> GraphOptimizer
    GraphOptimizer --> OptState
    OptState --> SubGraph
    SubGraph --> Rewriter
    Pass --> OptState

    GraphOptimizer --> |"apply()"| OptimizedModel["Optimized Model<br>(SymbolVarArray)"]
```

Sources: [src/gopt/impl/framework.cpp:101-108](), [src/gopt/include/megbrain/gopt/framework.h:41-65](), [src/gopt/include/megbrain/gopt/framework.h:77-111]()

### GraphOptimizer

The `GraphOptimizer` class is the entry point for the optimization process. It manages a collection of passes that are applied sequentially to a computational graph.

```cpp
// Creating and applying a graph optimizer
SymbolVarArray optimize_for_inference(
    const SymbolVarArray& dest_vars, 
    const OptimizeForInferenceOptions& opt) {
    return gopt::GraphOptimizer()
        .add_preset_passes(false, &opt, &dest_vars[0].node()->owner_graph()->options())
        .apply({dest_vars})
        .endpoint_vars();
}
```

Sources: [src/gopt/impl/inference.cpp:101-108]()

### Pass

The `Pass` class is the abstract base class for all optimization passes. Each pass implements a specific transformation on the graph.

```cpp
// Base class for all optimization passes
class Pass {
public:
    virtual const char* name() const = 0;
    virtual void apply(OptState& opt) const = 0;
    virtual ~Pass() = default;
};
```

Passes are responsible for traversing the graph, identifying optimization opportunities, and transforming the graph accordingly.

Sources: [src/gopt/include/megbrain/gopt/framework.h:316-321]()

### OptState

The `OptState` class represents the state of the optimization process. It maintains information about the graph being optimized, tracks variable replacements, and provides utilities for pass implementation.

Sources: [src/gopt/impl/framework.cpp:243-423]()

### SubGraph and Rewriter

The `SubGraph` class represents a computational graph to be optimized. It provides methods for traversing the graph in topological order and accessing the nodes.

The `SubGraph::Rewriter` class handles variable replacements during optimization. It ensures that when a variable is replaced, all its uses are correctly updated.

```cpp
// Example of using SubGraph::Rewriter to replace variables
auto rewriter = opt_state.graph().make_rewriter();
rewriter.replace_var(src_var, dst_var, "optimization reason");
rewriter.apply_inplace();
```

Sources: [src/gopt/impl/framework.cpp:31-146](), [src/gopt/impl/framework.cpp:77-111]()

## Optimization Passes

MegEngine provides a variety of optimization passes that target different aspects of the computational graph. Here's a visual overview of the main categories:

```mermaid
flowchart TD
    subgraph "Optimization Passes"
        direction TB
        
        subgraph "Parameter Optimization"
            ParamRedistribute["ParamRedistributePass<br>Redistributes parameters across operations"]
            ParamFuse["ParamFusePass<br>Fuses parameter operations"]
            ParamMerge["ParamMergePass<br>Merges multiple device tensors"]
        end
        
        subgraph "Format Optimization"
            TensorReformat["TensorReformatPass<br>Base class for tensor format conversions"]
            EnableTensorCore["EnableTensorCorePass<br>Enables NVIDIA Tensor Cores"]
            EnableCHWN4["EnableCHWN4Pass<br>Converts to CHWN4 format"]
            EnableNCHW4["EnableNCHW4Pass<br>Converts to NCHW4 format"]
            PaddingChannel["PaddingChannelPass<br>Pads channels to alignment boundary"]
        end
        
        subgraph "Operator Fusion"
            FuseConvBias["FuseConvBiasNonlinPass<br>Fuses convolution, bias and activation"]
            FuseConvBiasZ["FuseConvBiasZPass<br>Fuses ConvBias with element-wise operations"]
            FuseTypecvt["FuseTypecvtElemwisePass<br>Fuses type conversion with element-wise operations"]
        end
        
        subgraph "Type Conversion"
            ConvertF32ToF16["ConvertF32ToF16Pass<br>Converts float32 to float16"]
            ConvertBatchNorm["ConvertBatchNormToElemwisePass<br>Converts batch norm to element-wise operations"]
        end
    end
    
    TensorReformat --> EnableTensorCore
    TensorReformat --> EnableCHWN4
    TensorReformat --> EnableNCHW4
```

Sources: [src/gopt/include/megbrain/gopt/inference.h:16-30](), [src/gopt/include/megbrain/gopt/inference.h:40-66](), [src/gopt/include/megbrain/gopt/inference.h:98-118](), [src/gopt/include/megbrain/gopt/inference.h:190-234]()

### Parameter Optimization Passes

#### ParamRedistributePass

This pass redistributes parameters to optimize computations. For example, it can transform `conv(x, w) * k` to `conv(x, w*k)`, which eliminates the multiplication operation.

```cpp
// Example of ParamRedistributePass application
SymbolVar y0 = opr::Convolution::make(x * k, w);  // Before: multiply then convolve
SymbolVar y1;
unpack_vector(
    gopt::GraphOptimizer{}
        .add_pass<gopt::ParamRedistributePass>()
        .apply({{y0}})
        .endpoint_vars(),
    y1);  // After: equivalent to convolve with scaled weights
```

Sources: [src/gopt/impl/inference.cpp:216-424](), [src/gopt/include/megbrain/gopt/inference.h:16-30]()

#### ParamFusePass

This pass fuses operations that only depend on compile-time constants. It evaluates these operations at compile-time and replaces them with the resulting constant values.

```cpp
// Example of ParamFusePass application
auto p0 = mkcvar("p0", {1}), p1 = mkcvar("p1", {1});
auto z0 = x * (p0 + p1) + x / (p0 + p1);  // Operations on constants
SymbolVar z1;
unpack_vector(
    gopt::GraphOptimizer{}
        .add_pass<gopt::ParamFusePass>()
        .apply({{z0}})
        .endpoint_vars(),
    z1);  // Constants operations evaluated at compile-time
```

Sources: [src/gopt/impl/inference.cpp:425-605](), [src/gopt/include/megbrain/gopt/inference.h:40-66]()

#### ParamMergePass

This pass merges multiple `SharedDeviceTensor` operations into a single `MultipleDeviceTensorHolder`, reducing the number of operators in the graph.

Sources: [src/gopt/impl/inference.cpp:45-95](), [src/gopt/include/megbrain/gopt/inference.h:190-194]()

### Format Optimization Passes

#### TensorReformatPass

This is the base class for passes that convert tensor formats to optimize performance on specific hardware platforms.

Sources: [src/gopt/impl/tensor_reformat.cpp:49-187](), [src/gopt/include/megbrain/gopt/inference.h:209-234]()

#### EnableTensorCorePass

This pass converts tensors to the NCHWc32 format to enable NVIDIA Tensor Cores, which can significantly accelerate computation on supported GPUs.

```cpp
// Example of EnableTensorCorePass
SymbolVarArray optimize_with_tensorcore(const SymbolVarArray& vars) {
    return gopt::GraphOptimizer{}
        .add_pass<gopt::EnableTensorCorePass>()
        .apply({vars})
        .endpoint_vars();
}
```

Sources: [src/gopt/impl/tensor_reformat.cpp:189-621](), [src/gopt/include/megbrain/gopt/inference.h:239-249]()

#### EnableCHWN4Pass

This pass converts tensors to the CHWNc4 format, which can improve performance on NVIDIA GPUs by better utilizing the cache hierarchy.

Sources: [src/gopt/impl/tensor_reformat.cpp:623-706](), [src/gopt/include/megbrain/gopt/inference.h:255-264]()

#### EnableNCHW4Pass

This pass converts tensors to the NCHWc4 format, which is optimized for 4-channel tensor operations on CUDA devices.

Sources: [src/gopt/include/megbrain/gopt/inference.h:269-277]()

#### PaddingChannelPass

This pass pads tensor channels to specific alignment boundaries (like 4, 8, or 32), which can improve memory access patterns and vectorization on certain hardware.

```cpp
// Example of PaddingChannelPass
auto options = gopt::OptimizeForInferenceOptions{};
options.enable_nchw44();  // This will enable channel padding to multiple of 4
SymbolVar y_opt;
unpack_vector(gopt::optimize_for_inference({y}, options), y_opt);
```

Sources: [src/gopt/impl/padding_channel.cpp:37-181](), [src/gopt/test/padding_channel.cpp:63-140]()

### Operator Fusion Passes

#### FuseConvBiasNonlinPass

This pass fuses convolution, bias addition, and activation operations into a single operation, which can reduce memory bandwidth requirements and improve performance.

Sources: [src/gopt/include/megbrain/gopt/inference.h:132-137]()

#### FuseConvBiasZPass

This pass fuses `ConvBias` operations with element-wise operations, further reducing memory bandwidth requirements.

Sources: [src/gopt/include/megbrain/gopt/inference.h:142-146]()

#### FuseTypecvtElemwisePass

This pass fuses type conversion operations with element-wise operations, reducing memory bandwidth requirements and improving performance.

Sources: [src/gopt/include/megbrain/gopt/inference.h:199-203]()

### Type Conversion Passes

#### ConvertF32ToF16Pass

This pass converts operations from float32 to float16 precision, which can significantly reduce memory usage and potentially improve performance on hardware with float16 support.

```cpp
// Example of ConvertF32ToF16Pass
auto options = gopt::OptimizeForInferenceOptions{};
options.enable_f16_io_comp();  // This will enable float16 computation
SymbolVar y_opt;
unpack_vector(gopt::optimize_for_inference({y}, options), y_opt);
```

Sources: [src/gopt/impl/inference.cpp:608-685](), [src/gopt/include/megbrain/gopt/inference.h:71-93]()

#### ConvertBatchNormToElemwisePass

This pass converts batch normalization operations to equivalent element-wise operations, which can be more efficient for inference.

Sources: [src/gopt/include/megbrain/gopt/inference.h:123-128]()

## Algorithm Selection

MegEngine uses an algorithm selection mechanism to choose the most efficient implementation for each operation based on the specific inputs and hardware.

```mermaid
flowchart TB
    subgraph "Algorithm Selection Process"
        Input["Operation and Input Shapes"]
        Cache["Algorithm Cache<br>Check for cached algorithm"]
        Profiling["Profile Algorithms<br>Measure performance of candidates"]
        Heuristic["Heuristic Selection<br>Based on operation properties"]
        Selection["Algorithm Selection<br>Choose fastest or most efficient"]
        Output["Selected Algorithm and Workspace Size"]
    end
    
    Input --> Cache
    Cache -- "Cache Hit" --> Output
    Cache -- "Cache Miss" --> Strategy
    
    subgraph "Selection Strategy"
        Strategy["Determine Strategy<br>Based on ExecutionPolicy"]
        Strategy -- "PROFILE" --> Profiling
        Strategy -- "HEURISTIC" --> Heuristic
    end
    
    Profiling --> Selection
    Heuristic --> Selection
    Selection --> Output
```

Sources: [src/opr/impl/search_policy/algo_chooser.cpp:22-95](), [src/opr/include/megbrain/opr/search_policy/algo_chooser.h:40-56]()

### AlgoChooser

The `AlgoChooser` template class handles algorithm selection for operations. It supports caching, profiling, and heuristic-based selection.

```cpp
// Example of algorithm selection setup
size_t workspace = AlgoChooser<megdnn::ConvolutionForward>::setup_algo(
    {input_layout, filter_layout, output_layout},
    megdnn_opr, this, allow_weight_preprocess);
```

The algorithm selection process involves:
1. Checking if the algorithm is already cached for the given input shapes
2. If not cached, determining the selection strategy (profile, heuristic, etc.)
3. Selecting the algorithm based on the strategy
4. Caching the selected algorithm for future use

Sources: [src/opr/impl/search_policy/algo_chooser.cpp:22-95](), [src/opr/include/megbrain/opr/search_policy/algo_chooser.h:40-56]()

### ExecutionPolicy

The `ExecutionPolicy` struct controls how algorithms are selected. It includes:

- `strategy`: Selection strategy (PROFILE, HEURISTIC, REPRODUCIBLE)
- `workspace_limit`: Maximum workspace size allowed
- `algo`: Pre-selected algorithm (if any)

```cpp
// Example of modifying the execution policy
void modify_opr_algo_strategy_inplace(
    const VarNodeArrayView& dest_vars,
    opr::mixin::AlgoChooserHelper::ExecutionPolicy::Strategy strategy) {
    // Apply the given strategy to all operations in dest_vars
}
```

Sources: [src/gopt/impl/inference.cpp:152-186]()

### Weight Preprocessing

For operations like convolution, MegEngine can preprocess weights to optimize execution. This is handled by the `WeightPreprocessExecutor` mixin.

```cpp
// Example of weight preprocessing for convolution
void ConvolutionForward::scn_do_execute_preprocess() {
    megdnn_opr()->exec_preprocess(
        input(0)->layout(), input(1)->dev_tensor().as_megdnn(), output(0)->layout(),
        preprocessed_filter(),
        intl::get_megdnn_workspace_from_var(output().back()));
}
```

Sources: [src/opr/impl/dnn/convolution.cpp:195-354]()

## Optimizing for Inference

MegEngine provides specialized optimizations for inference through the `optimize_for_inference` function.

```mermaid
flowchart LR
    subgraph "Inference Optimization Pipeline"
        Input["Input Model"]
        ParamOpt["Parameter Optimization<br>Redistribute, Fuse, Merge"]
        FormatOpt["Format Optimization<br>Tensor format conversion"]
        FusionOpt["Operator Fusion<br>Fuse operations"]
        TypeOpt["Type Optimization<br>FP32->FP16 conversion"]
        Output["Optimized Model"]
    end
    
    Input --> ParamOpt --> FormatOpt --> FusionOpt --> TypeOpt --> Output
```

Sources: [src/gopt/impl/inference.cpp:101-108](), [src/gopt/include/megbrain/gopt/inference.h:321-341]()

### OptimizeForInferenceOptions

The `OptimizeForInferenceOptions` class provides control over which optimizations are applied during inference optimization.

Key options include:

- `enable_f16_io_comp()`: Enable float16 I/O computation
- `enable_f16_io_f32_comp()`: Enable float16 I/O with float32 computation
- `enable_nchw4()`: Enable NCHW4 tensor format
- `enable_nchw44()`: Enable NCHW44 tensor format
- `enable_nchw44_dot()`: Enable NCHW44_DOT tensor format for ARM dot product instructions
- `enable_nchw88()`: Enable NCHW88 tensor format
- `enable_nhwcd4()`: Enable NHWCD4 tensor format
- `enable_fuse_conv_bias_nonlinearity()`: Enable fusion of conv + bias + activation
- `enable_fuse_conv_bias_with_z()`: Enable fusion of conv + bias + z operations

Example usage:
```cpp
// Optimize for inference with specific options
auto options = gopt::OptimizeForInferenceOptions{};
options.enable_f16_io_comp();  // Use float16 for computation
options.enable_nchw4();        // Use NCHW4 tensor format
options.enable_fuse_conv_bias_nonlinearity(); // Fuse conv+bias+activation
SymbolVar optimized_model;
unpack_vector(gopt::optimize_for_inference({original_model}, options), 
              optimized_model);
```

Sources: [src/gopt/include/megbrain/gopt/inference.h:321-446]()

## Hardware-Specific Optimizations

MegEngine provides optimizations tailored to specific hardware platforms.

### NVIDIA GPU Optimizations

1. **Tensor Cores** - Enabled through `EnableTensorCorePass`, which converts tensors to NCHWc32 format
2. **CHWN4 Format** - Enabled through `EnableCHWN4Pass`, optimized for NVIDIA GPUs
3. **CUDA Algorithm Selection** - Profiles and selects the best CUDA kernels for operations

Sources: [src/gopt/impl/tensor_reformat.cpp:189-621](), [src/gopt/impl/tensor_reformat.cpp:623-706]()

### ARM CPU Optimizations

1. **NCHW44_DOT Format** - Enabled through `EnableNchw44DotPass`, optimized for ARM dot product instructions
2. **Channel Padding** - Aligns channels to architecture-specific boundaries for better vectorization

Sources: [src/gopt/include/megbrain/gopt/inference.h:311-319]()

## Optimization in Practice

To optimize a model using MegEngine's optimization system:

1. Create an instance of `OptimizeForInferenceOptions` and enable desired optimizations
2. Call `gopt::optimize_for_inference()` with the model and options
3. Use the optimized model for inference

```cpp
// Complete example of model optimization
SymbolVar original_model = /* your model */;

// Configure optimization options
auto options = gopt::OptimizeForInferenceOptions{};
options.enable_f16_io_comp();  // Use float16 computation
options.enable_nchw4();        // Use NCHW4 tensor format
options.enable_fuse_conv_bias_nonlinearity(); // Fuse operations

// Apply optimizations
SymbolVar optimized_model;
unpack_vector(gopt::optimize_for_inference({original_model}, options), 
              optimized_model);

// Compile and execute the optimized model
auto func = optimized_model.node()->owner_graph()->compile({optimized_model});
func->execute();
```

Sources: [src/gopt/test/inference.cpp:862-913]()

## Performance Considerations

When using MegEngine's optimization system, consider:

1. **Memory-Computation Tradeoffs** - Some optimizations (like algorithm selection) may use more memory for faster computation
2. **Precision Tradeoffs** - Float16 operations may be faster but less precise than float32
3. **Target Hardware** - Different optimizations are effective on different hardware platforms
4. **Model Characteristics** - Some optimizations are more effective for certain types of models

Sources: [src/gopt/impl/inference.cpp:130-150](), [src/opr/impl/search_policy/algo_chooser.cpp:49-52]()

---

# Page: Graph Optimization for Inference

# Graph Optimization for Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gopt/impl/folding_conv_dimshuffle.cpp](src/gopt/impl/folding_conv_dimshuffle.cpp)
- [src/gopt/impl/framework.cpp](src/gopt/impl/framework.cpp)
- [src/gopt/impl/inference.cpp](src/gopt/impl/inference.cpp)
- [src/gopt/impl/padding_channel.cpp](src/gopt/impl/padding_channel.cpp)
- [src/gopt/impl/tensor_reformat.cpp](src/gopt/impl/tensor_reformat.cpp)
- [src/gopt/include/megbrain/gopt/framework.h](src/gopt/include/megbrain/gopt/framework.h)
- [src/gopt/include/megbrain/gopt/inference.h](src/gopt/include/megbrain/gopt/inference.h)
- [src/gopt/test/inference.cpp](src/gopt/test/inference.cpp)
- [src/gopt/test/padding_channel.cpp](src/gopt/test/padding_channel.cpp)

</details>



Graph optimization for inference is a critical component of MegEngine that transforms computational graphs to improve inference performance. This page explains how MegEngine optimizes graphs specifically for inference scenarios, including parameter fusion, tensor format conversion, and other transformations that can significantly enhance execution speed and reduce memory usage.

For information about general graph optimization techniques, see [Basic Arithmetic Optimization](#5.2), and for algorithm selection strategies see [Algorithm Selection](#5.2).

## Overview of Inference Optimization

MegEngine's inference optimization applies a series of passes to transform a computation graph into a more efficient form without changing its functional behavior. These optimizations take advantage of the fact that during inference, many tensors (especially weights and biases) are constant and known at compile time, enabling optimizations like constant folding, operator fusion, and tensor format specialization.

The main entry point for these optimizations is the `optimize_for_inference` function, which applies a set of predefined optimizer passes based on specified options.

```mermaid
flowchart TD
    subgraph "Inference Optimization Pipeline"
        InputGraph["Input Computation Graph"]
        OptimizedGraph["Optimized Computation Graph"]
        
        subgraph "GraphOptimizer"
            direction LR
            ParamMerge["ParamMergePass<br>Merge tensor holders"]
            ParamRedistribute["ParamRedistributePass<br>Redistribute parameters"]
            ParamFuse["ParamFusePass<br>Fuse constant operations"]
            ConvertBN["ConvertBatchNormToElemwise<br>Convert BN to elemwise ops"]
            TensorFormat["TensorReformatPass<br>Convert tensor formats"]
            FuseConvBias["FuseConvBiasNonlinPass<br>Fuse Conv+Bias+Nonlin"]
        end
        
        InputGraph --> GraphOptimizer
        GraphOptimizer --> OptimizedGraph
    end
```

Sources: [src/gopt/impl/inference.cpp:101-108](), [src/gopt/include/megbrain/gopt/inference.h:397-398]()

## Core Components

The optimization framework consists of several key components that work together to transform the computation graph.

```mermaid
classDiagram
    class GraphOptimizer {
        -vector~unique_ptr~Pass~~ m_passes
        +add_pass(unique_ptr~Pass~)
        +apply(SubGraph)
        +apply_inplace(VarNodeArray&)
    }
    
    class Pass {
        <<abstract>>
        +name() const
        +apply(OptState&) const
    }
    
    class OptState {
        -SubGraph m_graph
        -GraphOptimizer* m_owner_optimizer
        +graph()
        +on_var_replaced(VarNode*, VarNode*, const char*)
    }
    
    class SubGraph {
        -SymbolVarArray m_endpoint_vars
        +make_rewriter()
        +iter(Callback)
    }
    
    class Rewriter {
        +auto_replace_outputs(OperatorNodeBase*)
        +replace_var(VarNode*, VarNode*, const char*)
        +apply_inplace()
    }
    
    GraphOptimizer --> Pass : contains
    Pass --> OptState : uses
    OptState --> SubGraph : contains
    SubGraph --> Rewriter : creates
```

Sources: [src/gopt/include/megbrain/gopt/framework.h:26-131](), [src/gopt/include/megbrain/gopt/framework.h:152-252](), [src/gopt/include/megbrain/gopt/framework.h:255-285](), [src/gopt/include/megbrain/gopt/framework.h:347-452]()

### GraphOptimizer

The `GraphOptimizer` class is the main orchestrator of the optimization process. It holds a collection of `Pass` objects and applies them sequentially to the computation graph. The class provides methods to add passes and apply them to a graph.

### Pass

`Pass` is an abstract base class for individual optimization passes. Each concrete pass implements a specific optimization technique. The framework includes many specialized passes for different optimization tasks.

### OptState

`OptState` represents the current state during the optimization process. It keeps track of variable replacements and provides methods to replace variables and check constraints.

### SubGraph

`SubGraph` represents a computation graph to be optimized, specified by its endpoint nodes. It provides methods to iterate over the graph and create a `Rewriter` to modify the graph.

### Rewriter

`Rewriter` is responsible for modifying the graph by replacing variables and operator outputs. It keeps track of replaced variables and ensures consistent updates.

Sources: [src/gopt/impl/framework.cpp:30-132](), [src/gopt/impl/framework.cpp:215-441](), [src/gopt/impl/framework.cpp:454-530](), [src/gopt/impl/framework.cpp:533-546]()

## Key Optimization Passes

MegEngine includes several specialized optimization passes for inference. Here are the most important ones:

### Parameter Redistribution and Fusion

Two key passes, `ParamRedistributePass` and `ParamFusePass`, work together to optimize parameter handling:

1. **ParamRedistributePass**: Redistributes parameters to more efficient locations in the graph. For example, it can convert `conv(x, w) * k` to `conv(x, w*k)`, moving constants to be computed at compile time.

2. **ParamFusePass**: Fuses operations that only depend on constant tensors by evaluating them at compile time. This reduces runtime computation by pre-computing constant expressions.

```mermaid
flowchart LR
    subgraph "Before Optimization"
        X1["Input X"]
        W1["Weight W"]
        K1["Constant K"]
        Conv1["Convolution"]
        Mul1["Multiply"]
        
        X1 --> Conv1
        W1 --> Conv1
        Conv1 --> Mul1
        K1 --> Mul1
    end
    
    subgraph "After ParamRedistributePass"
        X2["Input X"]
        W2["Weight W"]
        K2["Constant K"]
        MulW["Multiply"]
        Conv2["Convolution"]
        
        W2 --> MulW
        K2 --> MulW
        X2 --> Conv2
        MulW --> Conv2
    end
    
    subgraph "After ParamFusePass"
        X3["Input X"]
        WK["Fused Weight W*K"]
        Conv3["Convolution"]
        
        X3 --> Conv3
        WK --> Conv3
    end
```

Sources: [src/gopt/impl/inference.cpp:216-289](), [src/gopt/impl/inference.cpp:497-605](), [src/gopt/include/megbrain/gopt/inference.h:16-66]()

### Tensor Format Conversion

MegEngine provides several passes to convert tensor formats for efficient execution on different hardware:

1. **EnableTensorCorePass**: Converts tensors to formats that can utilize NVIDIA's Tensor Cores (e.g., NCHW32 format).

2. **EnableCHWN4Pass**: Converts to CHWN4 format for efficient execution on NVIDIA GPUs.

3. **EnableNCHW4Pass**: Converts to NCHW4 format for CUDA acceleration.

4. **EnableNchwxxPass**: Generic conversion to NCHWxx formats for different hardware.

These passes help optimize memory layout for better cache utilization and hardware-specific acceleration.

```mermaid
flowchart LR
    In["Input Tensor<br>(NCHW)"]
    TensorReformat["TensorReformatPass"]
    RelayoutPlaceholder["RelayoutPlaceholder"]
    ReformatManager["ReformatManager"]
    Out["Optimized Tensor<br>(NCHWxx)"]
    
    In --> TensorReformat
    TensorReformat --> RelayoutPlaceholder
    RelayoutPlaceholder --> ReformatManager
    ReformatManager --> Out
```

Sources: [src/gopt/impl/tensor_reformat.cpp:49-621](), [src/gopt/include/megbrain/gopt/inference.h:207-305]()

### Operator Fusion

Several passes fuse multiple operators into single, more efficient operators:

1. **FuseConvBiasNonlinPass**: Fuses convolution, bias addition, and nonlinearity operations into a single `ConvBias` operation.

2. **FuseConvBiasZPass**: Fuses `ConvBias` with Z operators.

3. **ConvertBatchNormToElemwisePass**: Converts batch normalization to simpler elementwise operations for inference.

4. **FuseTypecvtElemwisePass**: Fuses type conversion and elementwise operations.

These fusions reduce memory traffic and kernel launch overhead.

Sources: [src/gopt/include/megbrain/gopt/inference.h:129-146](), [src/gopt/include/megbrain/gopt/inference.h:197-203]()

### Precision Conversion

MegEngine supports converting between different numerical precisions to balance accuracy and performance:

1. **ConvertF32ToF16Pass**: Converts operations from float32 to float16 precision.

2. **Float16IOFloat32Compute**: Enables using float16 for input/output while keeping internal computation in float32 for better accuracy.

These conversions can significantly improve performance, especially on GPUs with good float16 support.

Sources: [src/gopt/include/megbrain/gopt/inference.h:70-93](), [src/gopt/impl/inference.cpp:608-685]()

## Configuration and Usage

MegEngine provides the `OptimizeForInferenceOptions` structure to control which optimizations are applied. The main entry point for applying these optimizations is the `optimize_for_inference` function:

```cpp
SymbolVarArray optimize_for_inference(
    const SymbolVarArray& dest_vars, 
    const OptimizeForInferenceOptions& opt = {}
);
```

Here's an example of how optimization options can be configured:

```cpp
auto options = gopt::OptimizeForInferenceOptions{};
options.enable_f16_io_f32_comp();          // Use float16 I/O with float32 computation
options.enable_fuse_conv_bias_nonlinearity(); // Fuse convolution, bias, and nonlinearity
options.enable_nchw44();                   // Use NCHW44 tensor format

SymbolVarArray optimized_vars = gopt::optimize_for_inference(original_vars, options);
```

The `optimize_for_inference` function applies a preset sequence of optimization passes based on the specified options:

1. Parameter merging and fusion
2. Tensor format conversion
3. Operator fusion
4. Precision conversion
5. Other specialized optimizations

Sources: [src/gopt/include/megbrain/gopt/inference.h:321-397](), [src/gopt/impl/inference.cpp:101-108]()

## Channel Padding Optimization

For hardware that benefits from specific tensor dimension alignments, MegEngine provides channel padding optimization. This ensures that the number of channels in tensors is aligned to hardware-preferred boundaries (e.g., multiples of 4, 8, 32, etc.).

The `PaddingChannelPass` adds padding to tensor channels to meet alignment requirements, which can significantly improve performance on certain devices, especially for operations like convolution.

```mermaid
flowchart TD
    In["Input Tensor<br>Channels: 3"]
    Conv["Convolution"]
    PaddingChannelPass["PaddingChannelPass"]
    PaddedTensor["Padded Tensor<br>Channels: 4"]
    OptimizedConv["Optimized Convolution"]
    Extract["Extract Original Channels"]
    Out["Output Tensor<br>Channels: 3"]
    
    In --> PaddingChannelPass
    PaddingChannelPass --> PaddedTensor
    PaddedTensor --> OptimizedConv
    OptimizedConv --> Extract
    Extract --> Out
```

Sources: [src/gopt/impl/padding_channel.cpp:36-357](), [src/gopt/test/padding_channel.cpp:63-184]()

## Performance Impact

The combined effect of these optimizations can be substantial:

1. **Memory Reduction**: Parameter fusion reduces memory footprint by pre-computing constants.
2. **Computational Efficiency**: Operator fusion reduces kernel launches and memory traffic.
3. **Hardware Utilization**: Tensor format specialization enables better utilization of hardware features.
4. **Throughput Improvement**: Mixed precision computation increases throughput, especially on GPUs.

The exact performance improvement depends on the model architecture, hardware, and which optimizations are applied.

## Example Optimization Pipeline

Here's a typical optimization pipeline for inference:

```mermaid
flowchart LR
    OriginalGraph["Original Computing Graph"]
    
    subgraph "Constant Optimization"
        ParamMerge["ParamMergePass"]
        ParamRedistribute["ParamRedistributePass"]
        ParamFuse["ParamFusePass"]
    end
    
    subgraph "Format Optimization"
        ConvertBN["ConvertBatchNormToElemwise"]
        TensorFormat["TensorReformatPass"]
        PaddingChannel["PaddingChannelPass"]
    end
    
    subgraph "Operator Fusion"
        FuseConvBias["FuseConvBiasNonlinPass"]
        FuseTypecvt["FuseTypecvtElemwisePass"]
    end
    
    subgraph "Precision Optimization"
        F32ToF16["ConvertF32ToF16Pass"]
    end
    
    OptimizedGraph["Optimized Computing Graph"]
    
    OriginalGraph --> ParamMerge
    ParamMerge --> ParamRedistribute
    ParamRedistribute --> ParamFuse
    
    ParamFuse --> ConvertBN
    ConvertBN --> TensorFormat
    TensorFormat --> PaddingChannel
    
    PaddingChannel --> FuseConvBias
    FuseConvBias --> FuseTypecvt
    
    FuseTypecvt --> F32ToF16
    F32ToF16 --> OptimizedGraph
```

Sources: [src/gopt/impl/inference.cpp:101-108](), [src/gopt/impl/framework.cpp:533-546]()

## Conclusion

Graph optimization for inference in MegEngine provides a powerful framework for transforming computational graphs to achieve better performance. By applying a series of specialized passes, MegEngine can significantly improve inference speed and reduce memory usage while maintaining functional correctness.

The system's modular design allows for easy extension with new optimization techniques, and its configuration options provide flexibility to balance performance and other requirements for different deployment scenarios.

---

# Page: Algorithm Selection

# Algorithm Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dnn/include/megdnn/algorithm_cache.h](dnn/include/megdnn/algorithm_cache.h)
- [dnn/include/megdnn/oprs/linalg.h](dnn/include/megdnn/oprs/linalg.h)
- [dnn/src/common/dot.cpp](dnn/src/common/dot.cpp)
- [dnn/src/cuda/conv_bias/algo.cpp](dnn/src/cuda/conv_bias/algo.cpp)
- [dnn/src/cuda/conv_bias/algo.h](dnn/src/cuda/conv_bias/algo.h)
- [dnn/src/cuda/conv_bias/cudnn_conv_base.cpp](dnn/src/cuda/conv_bias/cudnn_conv_base.cpp)
- [dnn/src/cuda/conv_bias/cudnn_conv_bias_activation.cpp](dnn/src/cuda/conv_bias/cudnn_conv_bias_activation.cpp)
- [dnn/src/cuda/conv_bias/cudnn_conv_bias_activation_base.cpp](dnn/src/cuda/conv_bias/cudnn_conv_bias_activation_base.cpp)
- [dnn/src/cuda/conv_bias/cudnn_conv_bias_activation_v8.cpp](dnn/src/cuda/conv_bias/cudnn_conv_bias_activation_v8.cpp)
- [dnn/src/cuda/conv_bias/cudnn_conv_v8.cpp](dnn/src/cuda/conv_bias/cudnn_conv_v8.cpp)
- [dnn/src/cuda/conv_bias/helper.cpp](dnn/src/cuda/conv_bias/helper.cpp)
- [dnn/src/cuda/conv_bias/helper.h](dnn/src/cuda/conv_bias/helper.h)
- [dnn/src/cuda/conv_bias/implicit_gemm_int8_nchw32_imma.cpp](dnn/src/cuda/conv_bias/implicit_gemm_int8_nchw32_imma.cpp)
- [dnn/src/cuda/conv_bias/opr_impl.cpp](dnn/src/cuda/conv_bias/opr_impl.cpp)
- [dnn/src/cuda/conv_bias/opr_impl.h](dnn/src/cuda/conv_bias/opr_impl.h)
- [dnn/src/cuda/convolution/opr_impl.cpp](dnn/src/cuda/convolution/opr_impl.cpp)
- [dnn/src/cuda/convolution3d/helper.h](dnn/src/cuda/convolution3d/helper.h)
- [dnn/src/cuda/convolution3d/opr_impl.cpp](dnn/src/cuda/convolution3d/opr_impl.cpp)
- [dnn/src/cuda/cudnn_wrapper.cpp](dnn/src/cuda/cudnn_wrapper.cpp)
- [dnn/src/cuda/cudnn_wrapper.h](dnn/src/cuda/cudnn_wrapper.h)
- [dnn/src/cuda/cudnn_wrapper_v8.cpp](dnn/src/cuda/cudnn_wrapper_v8.cpp)
- [dnn/src/cuda/cudnn_wrapper_v8.h](dnn/src/cuda/cudnn_wrapper_v8.h)
- [dnn/test/cuda/conv_bias.cpp](dnn/test/cuda/conv_bias.cpp)
- [dnn/test/cuda/conv_bias_int8.cpp](dnn/test/cuda/conv_bias_int8.cpp)
- [dnn/test/cuda/conv_v8.cpp](dnn/test/cuda/conv_v8.cpp)
- [imperative/python/megengine/tools/accuracy_shake_var_tree.py](imperative/python/megengine/tools/accuracy_shake_var_tree.py)
- [src/opr/impl/blas.cpp](src/opr/impl/blas.cpp)
- [src/opr/impl/blas.oprdecl](src/opr/impl/blas.oprdecl)
- [src/opr/impl/blas.sereg.h](src/opr/impl/blas.sereg.h)
- [src/opr/impl/dnn/convolution.cpp](src/opr/impl/dnn/convolution.cpp)
- [src/opr/impl/internal/megdnn_opr_wrapper.inl](src/opr/impl/internal/megdnn_opr_wrapper.inl)
- [src/opr/impl/internal/megdnn_opr_wrapper_megdnn_opr_meth_invoker_impl.inl](src/opr/impl/internal/megdnn_opr_wrapper_megdnn_opr_meth_invoker_impl.inl)
- [src/opr/impl/search_policy/algo_chooser.cpp](src/opr/impl/search_policy/algo_chooser.cpp)
- [src/opr/impl/search_policy/workspace_need_limit_getter.inl](src/opr/impl/search_policy/workspace_need_limit_getter.inl)
- [src/opr/include/megbrain/opr/blas.h](src/opr/include/megbrain/opr/blas.h)
- [src/opr/include/megbrain/opr/dnn/convolution.h](src/opr/include/megbrain/opr/dnn/convolution.h)
- [src/opr/include/megbrain/opr/search_policy/algo_chooser.h](src/opr/include/megbrain/opr/search_policy/algo_chooser.h)
- [src/opr/test/algo_chooser.cpp](src/opr/test/algo_chooser.cpp)
- [src/opr/test/blas.cpp](src/opr/test/blas.cpp)
- [src/opr/test/dnn/convolution.cpp](src/opr/test/dnn/convolution.cpp)
- [test/src/helper.cpp](test/src/helper.cpp)
- [test/src/include/megbrain/test/helper.h](test/src/include/megbrain/test/helper.h)

</details>



The Algorithm Selection system in MegEngine is responsible for choosing the optimal implementation for operations based on tensor properties, hardware capabilities, and performance requirements. This component is critical as it directly impacts execution speed, memory usage, and hardware compatibility.

For details about graph optimization techniques, see [Graph Optimization for Inference](#5.1).

## Purpose and Overview

MegEngine provides multiple algorithm implementations for operations like convolution and matrix multiplication. The Algorithm Selection system dynamically selects the most suitable implementation based on:

1. Input and output tensor shapes, data types, and memory layouts
2. Available hardware capabilities (e.g., CUDA compute capability)
3. Memory constraints (workspace limit)
4. Performance requirements

The system handles algorithm selection for key operations including:
- Convolution and ConvBias operations
- Matrix multiplication
- Pooling operations

Sources: [src/opr/impl/search_policy/algo_chooser.cpp:16-106](), [src/opr/include/megbrain/opr/search_policy/algo_chooser.h:32-56]()

## System Architecture

```mermaid
flowchart TD
    subgraph "Algorithm Selection System"
        AC["AlgoChooser<Opr>"]
        ACH["AlgoChooserHelper"]
        Cache["AlgorithmCache"]
    end

    subgraph "Input Constraints"
        Layouts["FixedTensorLayouts"]
        WorkspaceLimit["Workspace Limit"]
        HardwareCapabilities["Hardware Capabilities"]
    end

    subgraph "Algorithms"
        AlgoList["Algorithm Implementations"]
        AlgoAttrs["Algorithm Attributes\n- Reproducible\n- Accuracy Dependent\n- Shape Dependent"]
    end

    MGBOpr["MGB Operator"]
    MegDNNOpr["MegDNN Operator"]
    
    MGBOpr -->|"Execution Request"| AC
    Layouts --> AC
    WorkspaceLimit --> AC
    HardwareCapabilities --> AC
    
    AC -->|"Query"| Cache
    Cache -->|"Cache Hit/Miss"| AC
    AC -->|"Use/Select"| AlgoList
    AC -->|"Construct Policy"| ACH
    ACH -->|"Profile/Evaluate"| AlgoList
    AC -->|"Configure"| MegDNNOpr

    AlgoList --> AlgoAttrs
```

The main components of the algorithm selection system are:

1. **AlgoChooser**: A template class specialized for different operator types that selects algorithms
2. **AlgoChooserHelper**: Helps with algorithm profiling and execution policy construction
3. **AlgorithmCache**: Caches algorithm selection results to avoid repeated selection
4. **Algorithm Implementations**: The actual algorithms with different characteristics

Sources: [src/opr/include/megbrain/opr/search_policy/algo_chooser.h:42-56](), [src/opr/impl/search_policy/algo_chooser.cpp:21-95]()

## Algorithm Selection Process

```mermaid
flowchart TD
    StartExec["Operation Execution Request"] --> CheckCache["Check Algorithm Cache"]
    CheckCache -->|"Cache Hit"| UseCached["Use Cached Algorithm"]
    CheckCache -->|"Cache Miss"| IsPrealloc{"Is Preallocation Run?"}
    
    IsPrealloc -->|"Yes"| ReturnZero["Return 0 Workspace"]
    IsPrealloc -->|"No"| ProfileNeeded{"Profiling Required?"}
    
    ProfileNeeded -->|"Yes"| RunProfiler["Run AlgoChooserHelper Profiler"]
    ProfileNeeded -->|"No"| UseHeuristic["Select Algorithm by Heuristic"]
    
    RunProfiler --> SelectBest["Select Best Algorithm"]
    UseHeuristic --> ConstructPolicy["Construct Execution Policy"]
    
    SelectBest --> UpdateCache["Update Algorithm Cache"]
    ConstructPolicy --> UpdateCache
    
    UpdateCache --> ReturnWorkspace["Return Workspace Size"]
    UseCached --> ReturnWorkspace
    ReturnZero --> End["End"]
    ReturnWorkspace --> End
```

The algorithm selection process follows these steps:

1. **Cache Lookup**: Check if a cached algorithm exists for the current configuration
   ```cpp
   AlgorithmCache::Key cache_key(megdnn_opr->handle(), megdnn_opr->get_opr_type(), 
                                layouts.data(), layouts.size(), 
                                &megdnn_opr->param(), sizeof(megdnn_opr->param()));
   auto rst = AlgorithmCache::instance().get(cache_key);
   ```

2. **Preallocation Check**: Skip selection during preallocation runs
   ```cpp
   if (WorkspaceLimitGetter::is_prealloc_run(mgb_opr->owner_graph())) {
       return 0;
   }
   ```

3. **Algorithm Selection**:
   - If a custom algorithm chooser hook exists, use it
   - Otherwise, select based on heuristics or profiling
   ```cpp
   if (auto algo_choose_hook = mgb_opr->algo_chooser()) {
       policy = algo_choose_hook(mgb_opr);
       // ...
   }
   if (!policy.algo.valid()) {
       policy = Base::get_policy(helper);
   }
   ```

4. **Caching**: Store the selected algorithm for future use
   ```cpp
   AlgorithmCache::Result cache_result{policy, workspace, buf, param_buf};
   AlgorithmCache::instance().put(cache_key, cache_result);
   ```

Sources: [src/opr/impl/search_policy/algo_chooser.cpp:21-95](), [dnn/src/cuda/conv_bias/algo.h:124-142]()

## Algorithm Selection for Convolution

Convolution operations have numerous algorithm implementations, making algorithm selection particularly important. The code in `ConvBiasForwardImpl::get_algorithm_heuristic` shows the selection logic:

```mermaid
flowchart TD
    Start["ConvBias Algorithm Selection"] --> IsInt8{"Is INT8/Quantized?"}
    IsInt8 -->|"Yes"| CheckIMMA{"Is IMMA/Tensor Core\nSupported?"}
    IsInt8 -->|"No"| IsBFloat16{"Is BFloat16?"}
    
    CheckIMMA -->|"Yes"| TryTensorCore["Try Tensor Core Algorithms"]
    CheckIMMA -->|"No"| TryDotProd["Try Dot Product Algorithms"]
    
    IsBFloat16 -->|"Yes"| TryBFloat16["Try BFloat16 Algorithms"]
    IsBFloat16 -->|"No"| IsChannelwise{"Is Channel-wise\nConvolution?"}
    
    IsChannelwise -->|"Yes"| CheckKernelSize{"Is Large Kernel?"}
    IsChannelwise -->|"No"| TryCUDNN["Try CUDNN Algorithms"]
    
    CheckKernelSize -->|"Yes"| TryDepthwiseLarge["Try Depthwise Large Filter"]
    CheckKernelSize -->|"No"| TryChannelwise["Try Channel-wise Algorithms"]
    
    TryTensorCore --> TryFallback["Try Fallback Algorithms"]
    TryDotProd --> TryFallback
    TryBFloat16 --> TryFallback
    TryDepthwiseLarge --> TryFallback
    TryChannelwise --> TryFallback
    TryCUDNN --> TryFallback
    
    TryFallback --> End["Return Best Available Algorithm"]
```

Key factors in convolution algorithm selection:

1. **Data Type**: Different algorithms for FP32, FP16, INT8, INT4, etc.
2. **Layout**: NCHW, NHWC, NCHW4, NCHW32, etc.
3. **Hardware Capabilities**: Tensor cores, compute capability
4. **Convolution Type**: Standard, grouped, channel-wise, etc.
5. **Kernel Size**: Special optimizations for 1x1, large kernels, etc.

Available convolution algorithms include:
- CUDNN algorithms (various types)
- Channel-wise implementations
- Matrix multiplication-based algorithms
- Implicit GEMM implementations
- Specialized algorithms for quantized types

Sources: [dnn/src/cuda/conv_bias/opr_impl.cpp:44-238](), [dnn/src/cuda/conv_bias/algo.h:42-82](), [dnn/src/cuda/conv_bias/algo.cpp:7-107]()

## Algorithm Properties and Selection Criteria

Each algorithm has specific properties that affect selection:

| Property | Description | Code Example |
|----------|-------------|-------------|
| **Availability** | Whether the algorithm can execute with given inputs | `is_available(const SizeArgs& args)` |
| **Workspace Size** | Memory required for execution | `get_workspace_in_bytes(const SizeArgs& args)` |
| **Attributes** | Reproducibility, accuracy characteristics | `attribute()` returns `AlgoAttribute` flags |
| **Compatibility** | Hardware/tensor format requirements | Checks in `is_available()` |

The selection criteria consider:

1. **Algorithm Validity**: The algorithm must be able to execute the operation with given inputs
   ```cpp
   bool is_available(const SizeArgs& args) const override;
   ```

2. **Workspace Constraints**: The algorithm must respect workspace memory limits
   ```cpp
   bool is_available_wk(const SizeArgs& args, size_t limit) {
       return is_available(args) && get_workspace_in_bytes(args) <= limit;
   }
   ```

3. **Attributes**: Special requirements like reproducibility, accuracy consistency
   ```cpp
   bool is_available_attribute(
           const SizeArgs& args, 
           const AlgoAttribute& positive_attr = AlgoAttribute::REPRODUCIBLE,
           const AlgoAttribute& negative_attr = AlgoAttribute::DEFAULT,
           size_t limit = std::numeric_limits<size_t>::max()) {
       return contain_attribute_all(positive_attr) &&
              !contain_attribute_any(negative_attr) && 
              is_available_wk(args, limit);
   }
   ```

Sources: [dnn/src/cuda/conv_bias/algo.h:124-162](), [dnn/src/cuda/conv_bias/cudnn_conv_bias_activation.cpp:14-150]()

## Algorithm Profiling

For optimal performance, MegEngine can profile multiple algorithms to find the fastest one. This typically happens when:

1. No cached algorithm exists for the current configuration
2. The operation runs for the first time with a specific shape
3. Profiling is explicitly requested

The profiling process:

1. Filter algorithms based on hardware compatibility and memory constraints
2. Execute each compatible algorithm, measuring execution time
3. Select the fastest algorithm that meets all constraints
4. Cache the result for future use

Profiling behavior is controlled by computing graph options:
```cpp
rdnn::AlgoChooserDesc desc;
desc.shared_batch_size = cg->options().fast_run_config.shared_batch_size;
desc.binary_equal_between_batch = cg->options().fast_run_config.binary_equal_between_batch;
desc.no_profiling_on_shape_change = cg->options().no_profiling_on_shape_change;
```

Sources: [src/opr/impl/search_policy/algo_chooser.cpp:42-48](), [src/opr/search_policy/algo_chooser_helper.h:15-30]()

## Example: Convolution Algorithm Selection

Let's examine how algorithm selection works for convolution operations with CUDA hardware:

1. The convolution operation is created with specific parameters, inputs, and filter tensors
2. `AlgoChooser<megdnn::ConvolutionForward>::setup_algo` is called
3. The system checks if a cached algorithm exists for this configuration
4. If no cached algorithm exists, it:
   - Checks if this is a channel-wise convolution
   - Tries specialized algorithms for particular cases:
     - Implicit batched GEMM for convolutions with large kernels
     - Depthwise large filter algorithm for channel-wise convolutions with large filters
     - Channel-wise implementations for grouped convolutions
   - Tries cuDNN algorithms if appropriate
   - Tries matrix multiplication-based algorithms
   - Falls back to other compatible algorithms
5. The selected algorithm and workspace size are cached
6. The operation executes using the selected algorithm

Each algorithm class implements:
```cpp
bool is_available(const SizeArgs& args) const;
size_t get_workspace_in_bytes(const SizeArgs& args) const;
void exec(const ExecArgs& args) const;
```

These methods determine if the algorithm can run with the given inputs, how much workspace it needs, and perform the actual computation.

Sources: [dnn/src/cuda/conv_bias/opr_impl.cpp:44-238](), [dnn/src/cuda/conv_bias/algo.h:124-162](), [src/opr/impl/dnn/convolution.cpp:284-288]()

## The Role of AlgorithmCache

The `AlgorithmCache` plays a crucial role in performance by avoiding repeated algorithm selection:

```mermaid
classDiagram
    class AlgorithmCache {
        -std::unordered_map<Key, Result> m_cache
        +Result get(const Key& key)
        +void put(const Key& key, const Result& result)
        +static AlgorithmCache& instance()
    }
    
    class Key {
        +Handle* handle
        +uint64_t opr_type
        +const void* tensors_desc
        +size_t nr_tensors
        +const void* param
        +size_t param_size
    }
    
    class Result {
        +ImplExecutionPolicy policy
        +size_t workspace
        +SmallVector<size_t> m_buf
        +SmallVector<char> m_param_buf
    }
    
    AlgorithmCache -- Key : "indexes by"
    AlgorithmCache -- Result : "stores"
    
    class AlgoChooser~Opr~ {
        +size_t setup_algo()
    }
    
    AlgoChooser~Opr~ --> AlgorithmCache : "queries/updates"
```

The cache:
1. Maps configuration details (operator, tensor shapes, parameters) to algorithm choices
2. Stores execution policies and workspace requirements
3. Works across multiple executions of the same graph
4. Significantly reduces overhead for repeated operations

Sources: [src/opr/impl/search_policy/algo_chooser.cpp:25-32](), [megdnn/algorithm_cache.h]()

## Conclusion

The Algorithm Selection system is a critical component that directly impacts performance and hardware utilization. By dynamically selecting the most appropriate algorithm for each operation, MegEngine achieves:

1. Optimal execution speed for given hardware and input configurations
2. Efficient memory usage through appropriate workspace management
3. Hardware compatibility across different platforms
4. Consistent results through algorithm attribute enforcement

Understanding how algorithm selection works allows users to optimize their models and provides insight into MegEngine's performance characteristics.

Sources: [src/opr/impl/search_policy/algo_chooser.cpp](), [dnn/src/cuda/conv_bias/opr_impl.cpp](), [dnn/src/cuda/conv_bias/algo.h]()

---

# Page: CUDA Optimization

# CUDA Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dnn/include/megdnn/algorithm_cache.h](dnn/include/megdnn/algorithm_cache.h)
- [dnn/src/cuda/conv_bias/algo.cpp](dnn/src/cuda/conv_bias/algo.cpp)
- [dnn/src/cuda/conv_bias/algo.h](dnn/src/cuda/conv_bias/algo.h)
- [dnn/src/cuda/conv_bias/cudnn_conv_base.cpp](dnn/src/cuda/conv_bias/cudnn_conv_base.cpp)
- [dnn/src/cuda/conv_bias/cudnn_conv_bias_activation.cpp](dnn/src/cuda/conv_bias/cudnn_conv_bias_activation.cpp)
- [dnn/src/cuda/conv_bias/cudnn_conv_bias_activation_base.cpp](dnn/src/cuda/conv_bias/cudnn_conv_bias_activation_base.cpp)
- [dnn/src/cuda/conv_bias/cudnn_conv_bias_activation_v8.cpp](dnn/src/cuda/conv_bias/cudnn_conv_bias_activation_v8.cpp)
- [dnn/src/cuda/conv_bias/cudnn_conv_v8.cpp](dnn/src/cuda/conv_bias/cudnn_conv_v8.cpp)
- [dnn/src/cuda/conv_bias/helper.cpp](dnn/src/cuda/conv_bias/helper.cpp)
- [dnn/src/cuda/conv_bias/helper.h](dnn/src/cuda/conv_bias/helper.h)
- [dnn/src/cuda/conv_bias/implicit_gemm_int8_nchw32_imma.cpp](dnn/src/cuda/conv_bias/implicit_gemm_int8_nchw32_imma.cpp)
- [dnn/src/cuda/conv_bias/opr_impl.cpp](dnn/src/cuda/conv_bias/opr_impl.cpp)
- [dnn/src/cuda/conv_bias/opr_impl.h](dnn/src/cuda/conv_bias/opr_impl.h)
- [dnn/src/cuda/convolution/opr_impl.cpp](dnn/src/cuda/convolution/opr_impl.cpp)
- [dnn/src/cuda/convolution3d/helper.h](dnn/src/cuda/convolution3d/helper.h)
- [dnn/src/cuda/convolution3d/opr_impl.cpp](dnn/src/cuda/convolution3d/opr_impl.cpp)
- [dnn/src/cuda/cudnn_wrapper.cpp](dnn/src/cuda/cudnn_wrapper.cpp)
- [dnn/src/cuda/cudnn_wrapper.h](dnn/src/cuda/cudnn_wrapper.h)
- [dnn/src/cuda/cudnn_wrapper_v8.cpp](dnn/src/cuda/cudnn_wrapper_v8.cpp)
- [dnn/src/cuda/cudnn_wrapper_v8.h](dnn/src/cuda/cudnn_wrapper_v8.h)
- [dnn/test/cuda/conv_bias.cpp](dnn/test/cuda/conv_bias.cpp)
- [dnn/test/cuda/conv_bias_int8.cpp](dnn/test/cuda/conv_bias_int8.cpp)
- [dnn/test/cuda/conv_v8.cpp](dnn/test/cuda/conv_v8.cpp)
- [imperative/python/megengine/tools/accuracy_shake_var_tree.py](imperative/python/megengine/tools/accuracy_shake_var_tree.py)

</details>



This page documents the CUDA optimization strategies in MegEngine, focusing on how the framework leverages NVIDIA GPUs for maximizing deep learning performance. It covers algorithm selection mechanisms, Tensor Core utilization, data layout optimizations, and specialized algorithms for different data types and formats.

For broader information about general optimization techniques, see [Graph Optimization for Inference](#5.1) and [Algorithm Selection](#5.2).

## Algorithm Selection Framework

MegEngine implements a sophisticated algorithm selection framework that intelligently chooses the optimal CUDA implementation based on input tensor characteristics, available hardware, and performance requirements.

```mermaid
flowchart TB
    classDef algoClass fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef inputClass fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef decisionClass fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef selectedClass fill:#f9f9f9,stroke:#333,stroke-width:1px

    Input["Input Tensors and Parameters"]:::inputClass
    Input --> AlgoPack["AlgoPack\nRegistered Algorithms"]:::algoClass
    AlgoPack --> Heuristic["get_algorithm_heuristic()"]:::algoClass
    
    Heuristic --> CheckTensorFormat{"Check Tensor Format"}:::decisionClass
    CheckTensorFormat -->|"NCHW32/NCHW4"| SpecializedFormat["Format-Specific\nAlgorithms"]:::algoClass
    CheckTensorFormat -->|"NCHW/NHWC"| GeneralFormat["General Format\nAlgorithms"]:::algoClass
    
    SpecializedFormat --> CheckDataType{"Check Data Type"}:::decisionClass
    GeneralFormat --> CheckDataType
    
    CheckDataType -->|"Int8"| Int8Algos["Int8 Optimized\nAlgorithms"]:::algoClass
    CheckDataType -->|"Float16"| FP16Algos["FP16 Optimized\nAlgorithms"]:::algoClass
    CheckDataType -->|"Float32"| FP32Algos["FP32 Optimized\nAlgorithms"]:::algoClass
    CheckDataType -->|"BFloat16"| BF16Algos["BF16 Optimized\nAlgorithms"]:::algoClass
    
    Int8Algos --> CheckGPUCap
    FP16Algos --> CheckGPUCap
    FP32Algos --> CheckGPUCap
    BF16Algos --> CheckGPUCap
    
    CheckGPUCap{"Check GPU\nCompute Capability"}:::decisionClass
    CheckGPUCap -->|"≥ 7.5"| TensorCoreAlgos["Tensor Core\nAlgorithms"]:::algoClass
    CheckGPUCap -->|"< 7.5"| StandardAlgos["Standard CUDA\nAlgorithms"]:::algoClass
    
    TensorCoreAlgos --> CheckCUDNN
    StandardAlgos --> CheckCUDNN
    
    CheckCUDNN{"Check cuDNN\nCompatibility"}:::decisionClass
    CheckCUDNN -->|"Compatible"| CUDNNAlgos["cuDNN\nAlgorithms"]:::algoClass
    CheckCUDNN -->|"Not Compatible"| CustomAlgos["Custom CUDA\nAlgorithms"]:::algoClass
    
    CUDNNAlgos --> FinalAlgo
    CustomAlgos --> FinalAlgo
    
    FinalAlgo["Selected Algorithm"]:::selectedClass
```

The algorithm selection begins in `get_algorithm_heuristic()`, which evaluates various factors:

1. **Tensor format** (NCHW, NHWC, NCHW4, NCHW32, etc.)
2. **Data type** (float32, float16, int8, etc.)
3. **GPU compute capability** (for Tensor Core algorithms)
4. **Kernel size** and input dimensions
5. **Available workspace memory**
6. **Algorithm attributes** (reproducibility, accuracy)

Sources: [dnn/src/cuda/conv_bias/opr_impl.cpp:44-238](), [dnn/src/cuda/conv_bias/algo.h:38-165](), [dnn/src/cuda/conv_bias/algo.cpp:7-108]()

## Key CUDA Optimization Techniques

### Tensor Core Utilization

MegEngine extensively leverages NVIDIA's Tensor Cores for accelerated matrix operations:

```mermaid
flowchart TB
    classDef tensorClass fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef algorithmClass fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef architectureClass fill:#f9f9f9,stroke:#333,stroke-width:1px

    TensorCore["NVIDIA Tensor Cores"]:::tensorClass
    
    TensorCore --> FP16["FP16 Tensor Core\nOperations"]:::algorithmClass
    TensorCore --> INT8["INT8 Tensor Core\nOperations"]:::algorithmClass
    TensorCore --> INT4["INT4 Tensor Core\nOperations"]:::algorithmClass
    
    FP16 --> HMMA["HMMA (Half-Precision\nMatrix Multiply-Accumulate)"]:::algorithmClass
    INT8 --> IMMA["IMMA (Integer\nMatrix Multiply-Accumulate)"]:::algorithmClass
    INT4 --> Int4IMMA["INT4 IMMA\nOperations"]:::algorithmClass
    
    HMMA --> AlgoFP16["AlgoFloat16NCHWHMMAImplicitBatchedGemm"]:::algorithmClass
    IMMA --> AlgoIMMA1["AlgoInt8NCHW32IMMAImplicitGemm"]:::algorithmClass
    IMMA --> AlgoIMMA2["AlgoInt8CHWN4IMMAImplicitGemm"]:::algorithmClass
    Int4IMMA --> AlgoInt4_1["AlgoInt4Int4NCHW64IMMAImplicitGemm"]:::algorithmClass
    Int4IMMA --> AlgoInt4_2["AlgoUInt4Int4NCHW64IMMAImplicitGemm"]:::algorithmClass
    
    AlgoFP16 --- Volta["Volta (SM_70+)"]:::architectureClass
    AlgoIMMA1 --- Turing["Turing (SM_75+)"]:::architectureClass
    AlgoIMMA2 --- Turing
    AlgoInt4_1 --- Turing
    AlgoInt4_2 --- Turing
```

Different algorithm classes are implemented to leverage specific Tensor Core features:

- `AlgoInt8NCHW32IMMAImplicitGemm`: Uses INT8 Tensor Core operations (IMMA) for NCHW32 layout
- `AlgoFloat16NCHWHMMAImplicitBatchedGemm`: Uses FP16 Tensor Core operations (HMMA)
- `AlgoInt4Int4NCHW64IMMAImplicitGemm`: Uses INT4 Tensor Core operations for higher throughput

Each algorithm checks hardware compatibility before execution:

```cpp
available &= is_compute_capability_required(7, 5); // For Turing+ Tensor Cores
```

Sources: [dnn/src/cuda/conv_bias/implicit_gemm_int8_nchw32_imma.cpp:12-72](), [dnn/src/cuda/conv_bias/algo.h:575-590](), [dnn/src/cuda/conv_bias/algo.cpp:216-240]()

### Data Layout Optimizations

MegEngine implements multiple tensor layouts optimized for different GPU architectures and algorithms:

| Layout Format | Description | Optimized For |
|---------------|-------------|---------------|
| NCHW | Standard layout (batch, channels, height, width) | General purpose, cuDNN |
| NHWC | Channels-last layout | Newer architectures, memory coalescing |
| NCHW4 | Channel dimension padded to multiples of 4 | INT8 operations, DP4A instructions |
| NCHW8 | Channel dimension padded to multiples of 8 | INT8 operations on specific architectures |
| NCHW32 | Channel dimension padded to multiples of 32 | INT8 Tensor Core operations |
| CHWN4 | Alternative layout for INT8 operations | Better memory locality for some kernels |
| NCHW64 | Channel dimension padded to multiples of 64 | INT4 Tensor Core operations |

The framework automatically handles layout transformations when needed:

```cpp
cudnn_check(cudnnSetTensor4dDescriptor(
        desc, to_cudnn_format(format), to_cudnn_dtype(layout.dtype, format),
        layout.shape[0], layout.shape[c_pos] * 32,
        layout.shape[spatial_pos + 0], layout.shape[spatial_pos + 1]));
```

Sources: [dnn/src/cuda/cudnn_wrapper.cpp:109-149](), [dnn/src/cuda/conv_bias/helper.cpp:124-166](), [dnn/src/cuda/conv_bias/algo.h:697-725]()

## cuDNN Integration

MegEngine tightly integrates with NVIDIA's cuDNN library for high-performance deep learning operations:

```mermaid
flowchart TB
    classDef wrapperClass fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef algoClass fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef execClass fill:#f9f9f9,stroke:#333,stroke-width:1px

    CUDNN["cuDNN Library"]
    
    CUDNN --> Wrapper["CUDNNWrapper\ncudnn_wrapper.cpp"]:::wrapperClass
    Wrapper --> TensorDesc["TensorDesc\nTensor descriptor wrapper"]:::wrapperClass
    Wrapper --> FilterDesc["FilterDesc\nFilter descriptor wrapper"]:::wrapperClass
    Wrapper --> ConvDesc["ConvDesc\nConvolution descriptor wrapper"]:::wrapperClass
    Wrapper --> FormatConv["to_cudnn_format()\nto_cudnn_dtype()"]:::wrapperClass
    
    TensorDesc --> Algorithms["cuDNN Algorithm\nAbstractions"]:::algoClass
    FilterDesc --> Algorithms
    ConvDesc --> Algorithms
    
    Algorithms --> ConvAlgo["AlgoCUDNNConv\nWraps cudnn convolution"]:::algoClass
    Algorithms --> ConvBiasAlgo["AlgoCUDNNConvBiasActivation\nWraps fused operations"]:::algoClass
    Algorithms --> ConvV8["AlgoCUDNNConvV8\nCuDNN v8 frontend API"]:::algoClass
    
    ConvAlgo --> Exec["Execute cuDNN\nOperations"]:::execClass
    ConvBiasAlgo --> Exec
    ConvV8 --> Exec
```

The integration includes several components:

1. **Wrapper Classes**: Encapsulate cuDNN descriptors and handle conversions between MegEngine and cuDNN formats
   - `TensorDesc`: Wraps `cudnnTensorDescriptor_t`
   - `FilterDesc`: Wraps `cudnnFilterDescriptor_t`
   - `ConvDesc`: Wraps `cudnnConvolutionDescriptor_t`

2. **Algorithm Classes**: Implement MegEngine algorithms using cuDNN primitives
   - `AlgoCUDNNConv`: Uses basic cuDNN convolution
   - `AlgoCUDNNConvBiasActivation`: Uses fused conv+bias+activation for better performance
   - `AlgoCUDNNConvV8`: Uses the newer cuDNN v8 frontend API (in development)

3. **Extensions**: MegEngine extends cuDNN with custom algorithms when needed:
   - Fallback mechanisms when cuDNN doesn't support specific layouts or operations
   - Custom implementations for operations not covered by cuDNN

Sources: [dnn/src/cuda/cudnn_wrapper.cpp:9-99](), [dnn/src/cuda/conv_bias/cudnn_conv_bias_activation.cpp:14-202](), [dnn/src/cuda/cudnn_wrapper_v8.cpp:1-62]()

## Specialized CUDA Algorithms

### Quantized Type Optimizations

MegEngine implements specialized algorithms for quantized operations, enabling efficient inference on various hardware:

| Algorithm | Data Type | Description |
|-----------|-----------|-------------|
| `AlgoMatmul8x8x32` | INT8 | Matrix multiplication for INT8 using im2col+GEMM |
| `AlgoChanwise8x8x32` | INT8 | Optimized channel-wise INT8 convolution |
| `AlgoInt8CHWN4DotProdImplicitGemm` | INT8 | Uses DP4A instructions on Pascal+ |
| `AlgoInt8NCHW32IMMAImplicitGemm` | INT8 | Uses INT8 Tensor Cores on Turing+ |
| `AlgoInt4Int4NCHW64IMMAImplicitGemm` | INT4 | Uses INT4 Tensor Cores for higher throughput |
| `AlgoQUInt4x4x32WMMA` | UINT4 | Uses WMMA operations for unsigned INT4 |

These algorithms manage quantization scales to maintain computational accuracy:

```cpp
void AlgoCUDNNConvBiasActivation::cudnn_execute(...) {
    // Manage scales for quantized computation
    std::pair<float, float> scales = cudnn_get_conv_bias_act_scale_param(
            args.src_tensor->layout, args.dst_tensor->layout,
            args.filter_tensor->layout, args.bias_tensor->layout,
            args.z_tensor->layout);
    float alpha = scales.first;
    float beta = scales.second;
    // ...
}
```

Sources: [dnn/src/cuda/conv_bias/algo.h:495-518](), [dnn/src/cuda/conv_bias/algo.h:575-590](), [dnn/test/cuda/conv_bias_int8.cpp:18-59]()

### Tensor Format-Specific Optimizations

Different tensor formats require specialized algorithms for optimal performance:

1. **NCHW Optimizations**:
   - Standard format compatible with most cuDNN algorithms
   - `AlgoMatmul` and `AlgoBatchedMatmul` for 1x1 convolutions

2. **NHWC Optimizations**:
   - Better memory access patterns on modern GPUs
   - `AlgoInt8NHWCIMMAImplicitGemm` for INT8 Tensor Core acceleration

3. **NCHW4/NCHW32 Optimizations**:
   - Channel-packed formats for INT8 computation
   - `AlgoInt8NCHW4DotProdImplicitGemm` leverages DP4A instructions
   - `AlgoInt8NCHW32IMMAImplicitGemm` uses INT8 Tensor Cores

4. **CHWN4 Optimizations**:
   - Alternative memory layout for better cache utilization
   - `AlgoInt8CHWN4DotProdImplicitGemm` achieves better memory coalescing

Sources: [dnn/test/cuda/conv_bias_int8.cpp:159-177](), [dnn/src/cuda/conv_bias/algo.cpp:216-240](), [dnn/src/cuda/conv_bias/algo.cpp:365-376]()

## Performance Considerations

When optimizing CUDA performance in MegEngine, consider these factors:

### Algorithm Selection Criteria

The framework's algorithm selection considers several factors:

1. **GPU Architecture**:
   - Pascal (SM_60+): Supports DP4A instructions for INT8
   - Volta (SM_70+): Adds FP16 Tensor Cores
   - Turing (SM_75+): Adds INT8/INT4 Tensor Cores

2. **Convolution Characteristics**:
   - Small kernels (1x1): Often fastest with `AlgoBatchedMatmul`
   - Large kernels: May benefit from `AlgoDepthwiseLargeFilter`
   - Channel-wise convolutions: Specialized `AlgoChanwise` variants

3. **Memory Constraints**:
   - Workspace-limited environments: Choose algorithms with smaller memory footprint
   - High-throughput needs: Allow larger workspace for faster algorithms

```cpp
// Special handling for channel-wise convolution
const bool is_chanwise = (args.filter_meta.format == Param::Format::NCHW &&
                          args.filter_meta.group == src[1]) ||
                         (args.filter_meta.format == Param::Format::NCHW4 &&
                          args.filter_meta.group == src[1] * 4) ||
                         (args.filter_meta.format == Param::Format::NCHW32 &&
                          args.filter_meta.group == src[1] * 32);
// prefer special chanwise impl since as the group conv of cudnn
// whose version is lower than v7.5.0 is still slower than our
// implementation in many channel-wise cases
const bool slow_cudnn_chanwise_impl =
        CUDNN_MAJOR < 7 || (CUDNN_MAJOR == 7 && CUDNN_MINOR < 5);
```

### Performance Tuning Tips

1. **Tensor Layout Selection**:
   - For INT8 inference: Use NCHW32 layout on Turing+ GPUs
   - For general purpose: NHWC may have better memory access patterns on newer GPUs

2. **Algorithm Testing**:
   - Use `get_all_algorithms()` to identify all supported algorithms
   - Benchmark them on your specific workload to find the fastest

3. **Mixed Precision**:
   - On Volta+ GPUs, use FP16 computation for training
   - On Turing+ GPUs, use INT8 for inference when possible

Sources: [dnn/src/cuda/conv_bias/opr_impl.cpp:130-147](), [dnn/test/cuda/conv_bias.cpp:412-533](), [dnn/src/cuda/cudnn_wrapper.cpp:74-99]()

## Profiling and Optimization

MegEngine includes tools for profiling CUDA performance:

```cpp
#if MEGDNN_WITH_BENCHMARK
TEST_F(CUDA, BENCHMARK_CONV_BIAS_NCHW4_INT8) {
    require_compute_capability(6, 1);
    Benchmarker<ConvBiasForward> bencher(handle_cuda());
    bencher.set_display(false);
    // ... benchmarking code ...
    auto time_in_ms = bencher.execs({inp, kern, {1, co, 1, 1}, {}, out}) / nr_times;
    auto ops_nchw =
            2.0 * b * co * ho * wo * ci * fh * fw / (time_in_ms * 1e-3) * 1e-12;
    printf("inp=%s, kern=%s, out=%s, time: %.2fms, perf: %.2f Tops "
           "(NCHW)\n",
           inp.to_string().c_str(), kern.to_string().c_str(),
           out.to_string().c_str(), time_in_ms, ops_nchw);
}
#endif
```

This benchmark code in [dnn/test/cuda/conv_bias.cpp:412-533]() shows how to measure the performance of different algorithms in TFLOPS.

## Supported CUDA Features

MegEngine supports a wide range of CUDA features across different GPU architectures:

| CUDA Feature | Min. GPU | MegEngine Implementation |
|--------------|----------|--------------------------|
| Basic CUDA Kernels | SM_30+ | All platforms |
| DP4A Instructions | SM_61+ | `AlgoInt8CHWN4DotProdImplicitGemm` |
| FP16 Tensor Cores | SM_70+ | `AlgoFloat16NCHWHMMAImplicitBatchedGemm` |
| INT8 Tensor Cores | SM_75+ | `AlgoInt8NCHW32IMMAImplicitGemm` |
| INT4 Tensor Cores | SM_75+ | `AlgoUInt4Int4NCHW64IMMAImplicitGemm` |
| BFloat16 Support | SM_80+ | `AlgoBFloat16` |

Sources: [dnn/src/cuda/conv_bias/algo.h:697-725](), [dnn/src/cuda/conv_bias/implicit_gemm_int8_nchw32_imma.cpp:59-61](), [dnn/src/cuda/conv_bias/algo.cpp:47-49]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dnn/src/atlas/param_pack/opr_impl.h](dnn/src/atlas/param_pack/opr_impl.h)
- [dnn/test/atlas/param_pack.cpp](dnn/test/atlas/param_pack.cpp)
- [imperative/python/megengine/autodiff/grad_manager.py](imperative/python/megengine/autodiff/grad_manager.py)
- [imperative/python/megengine/core/autodiff/grad.py](imperative/python/megengine/core/autodiff/grad.py)
- [imperative/python/megengine/distributed/__init__.py](imperative/python/megengine/distributed/__init__.py)
- [imperative/python/megengine/distributed/functional.py](imperative/python/megengine/distributed/functional.py)
- [imperative/python/megengine/distributed/group.py](imperative/python/megengine/distributed/group.py)
- [imperative/python/megengine/distributed/helper.py](imperative/python/megengine/distributed/helper.py)
- [imperative/python/megengine/distributed/launcher.py](imperative/python/megengine/distributed/launcher.py)
- [imperative/python/megengine/distributed/server.py](imperative/python/megengine/distributed/server.py)
- [imperative/python/megengine/jit/partial_tracing.py](imperative/python/megengine/jit/partial_tracing.py)
- [imperative/python/megengine/utils/future.py](imperative/python/megengine/utils/future.py)
- [imperative/python/src/grad.cpp](imperative/python/src/grad.cpp)
- [imperative/python/src/grad.h](imperative/python/src/grad.h)
- [imperative/python/src/grad_override.cpp](imperative/python/src/grad_override.cpp)
- [imperative/python/test/integration/test_param_pack.py](imperative/python/test/integration/test_param_pack.py)
- [imperative/python/test/integration/test_xla_dist_training.py](imperative/python/test/integration/test_xla_dist_training.py)
- [imperative/python/test/unit/core/test_autodiff.py](imperative/python/test/unit/core/test_autodiff.py)
- [imperative/python/test/unit/distributed/test_distributed.py](imperative/python/test/unit/distributed/test_distributed.py)
- [imperative/python/test/unit/functional/test_functional_distributed.py](imperative/python/test/unit/functional/test_functional_distributed.py)
- [imperative/python/test/unit/module/test_batchnorm.py](imperative/python/test/unit/module/test_batchnorm.py)
- [imperative/python/test/unit/xla/test_xla_training.py](imperative/python/test/unit/xla/test_xla_training.py)
- [imperative/src/impl/transformations/scalar.cpp](imperative/src/impl/transformations/scalar.cpp)
- [imperative/src/include/megbrain/imperative/transformations/scalar.h](imperative/src/include/megbrain/imperative/transformations/scalar.h)
- [src/opr-mm/impl/megray_helper.cpp](src/opr-mm/impl/megray_helper.cpp)

</details>



This document provides technical details about MegEngine's distributed training implementation, which allows users to train models across multiple devices and multiple machines. The distributed training system handles inter-process communication, gradient synchronization, and model parameter distribution for data-parallel training.

For cross-device computation without training (inference-only), see [Device Abstraction](#4).

## Architecture Overview

MegEngine's distributed training system comprises several key components:

1. **Process Group Management**: Coordinates processes across devices/machines
2. **Collective Communication**: Provides primitives for cross-device data exchange
3. **Gradient Management**: Synchronizes gradients across devices during backpropagation
4. **Launcher**: Simplifies the creation and management of distributed processes

```mermaid
graph TB
    UserCode["User Training Code"] --> DistributedAPI["Distributed API"]
    DistributedAPI --> ProcessGroup["Process Group Management"]
    DistributedAPI --> GradientManagement["Gradient Management"]
    DistributedAPI --> CollectiveComm["Collective Communication"]
    
    ProcessGroup --> ServerClient["Server-Client Architecture"]
    GradientManagement --> AllReduceCallback["AllReduceCallback"]
    
    AllReduceCallback --> ParamPack["Parameter Packing"]
    
    CollectiveComm --> AllReduceOps["all_reduce_* operations"]
    CollectiveComm --> BcastOps["broadcast/gather operations"]
    CollectiveComm --> RemoteComm["remote_send/recv operations"]
```

Sources: 
- [imperative/python/megengine/distributed/__init__.py]()
- [imperative/python/megengine/distributed/helper.py]()
- [imperative/python/megengine/distributed/functional.py]()

## Process Group and Initialization

### Group Concept

At the core of MegEngine's distributed system is the `Group` concept, which represents a collection of processes that participate in collective operations. Each process in a group is identified by a rank.

```mermaid
classDiagram
    class Group {
        +proc_ranks: List[int]
        +size: int
        +rank: int
        +key: string
        +comp_node: string
        +is_single_machine: bool
        +reset(proc_ranks)
        +check(proc_ranks)
    }
    
    class WORLD {
        <<constant>>
    }
    
    WORLD --|> Group
```

The most important group is the `WORLD` group, which represents all available processes.

Sources:
- [imperative/python/megengine/distributed/group.py:30-94]()

### Process Initialization

Before using distributed functionality, the process group must be initialized:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Init as init_process_group()
    participant Client as Client
    participant Server as Server
    
    User->>Init: init_process_group(master_ip, port, world_size, rank, device, backend)
    Init->>Client: Create client to master
    Client->>Server: Connect to master server
    Init->>Init: Setup WORLD group
    Init->>Init: Set default device
    Init->>Init: Initialize backend communication
```

The initialization requires:
- `master_ip`: IP address of the master node
- `port`: Server port for communication
- `world_size`: Total number of processes
- `rank`: Current process rank
- `device`: GPU device ID for this process
- `backend`: Communication backend ("nccl", "rccl", etc.)

Sources:
- [imperative/python/megengine/distributed/group.py:101-170]()
- [imperative/python/megengine/distributed/server.py:14-47]()

## Communication Primitives

MegEngine provides several collective communication operations essential for distributed training:

| Operation | Description | Main Use in Training |
|-----------|-------------|----------------------|
| `all_reduce_sum` | Sums tensors across processes, result to all | Gradient synchronization |
| `broadcast` | Sends a tensor from root to all processes | Model broadcasting |
| `all_gather` | Gathers tensors from all processes to all | Parameter collection |
| `reduce_scatter_sum` | Reduces and scatters tensor chunks | Optimized gradient distribution |
| `reduce_sum` | Reduces tensors to root process only | Single-node aggregation |
| `remote_send`/`remote_recv` | Point-to-point communication | Custom communication patterns |

Each operation is implemented using the `CollectiveComm` operator with different modes.

```mermaid
graph TB
    subgraph "Tensor Communication Flow"
        Input1["Process 0\nInput Tensor"] 
        Input2["Process 1\nInput Tensor"]
        
        Input1 -->|"all_reduce_sum()"| Sum["Sum Operation"]
        Input2 -->|"all_reduce_sum()"| Sum
        
        Sum --> Result1["Process 0\nReduced Tensor"]
        Sum --> Result2["Process 1\nReduced Tensor"]
        
        Input1 -->|"broadcast()"| Bcast["Broadcast Operation"]
        Input2 -.->|"not used"| Bcast
        
        Bcast --> BResult1["Process 0\nBroadcast Result"]
        Bcast --> BResult2["Process 1\nBroadcast Result"]
    end
```

Sources:
- [imperative/python/megengine/distributed/functional.py:141-518]()
- [src/opr-mm/impl/megray_helper.cpp:8-59]()

## Gradient Management

For effective distributed training, gradients need to be synchronized across all processes. MegEngine provides the `AllreduceCallback` mechanism to handle this.

```mermaid
sequenceDiagram
    participant Model as Neural Network
    participant GradMgr as GradManager
    participant ARCB as AllreduceCallback
    participant Comm as Collective Communication
    
    Note over Model,Comm: Training Initialization
    Model->>GradMgr: attach(model.parameters())
    GradMgr->>ARCB: make_allreduce_cb("mean")
    Model->>GradMgr: attach(model.parameters(), callbacks=[ARCB])
    
    Note over Model,Comm: Forward & Backward Pass
    Model->>GradMgr: backward(loss)
    GradMgr->>ARCB: __call__(param, grad)
    ARCB->>ARCB: Collect gradients
    
    Note over ARCB: Tensor Fusion Logic
    ARCB->>ARCB: Group by dtype
    ARCB->>ARCB: Check if size > threshold
    
    ARCB->>Comm: pack_allreduce_split()
    Comm->>Comm: all_reduce_sum()
    Comm-->>ARCB: synchronized gradients
    
    alt reduce_method == "mean"
        ARCB->>ARCB: grad /= group.size
    end
    
    ARCB-->>Model: Update parameter.grad
```

The `AllreduceCallback` is registered with the `GradManager` during training setup and is called during the backward pass to handle gradient synchronization.

Sources:
- [imperative/python/megengine/distributed/helper.py:208-301]()
- [imperative/python/megengine/autodiff/grad_manager.py:16-397]()

### Tensor Fusion Optimization

A key optimization in MegEngine's distributed training is tensor fusion, where gradients of the same data type are packed together before communication to reduce overhead.

```mermaid
graph TB
    GradCollection["Collect gradients"] --> GroupByType["Group by dtype"]
    GroupByType --> CheckSize["Check size > threshold"]
    
    CheckSize -->|Yes| Pack["Parameter packing"]
    CheckSize -->|No| AddMore["Add more gradients"]
    AddMore --> CheckSize
    
    Pack --> AllReduce["All-reduce packed tensor"]
    AllReduce --> Split["Split result back"]
    Split --> UpdateGrads["Update original gradients"]
```

The process:
1. Gradients are collected by data type
2. When accumulated size exceeds threshold, they're packed together
3. A single all-reduce operation is performed on the packed tensor
4. The result is split back to update the original gradients

This significantly reduces communication overhead, especially for models with many small parameters.

Sources:
- [imperative/python/megengine/distributed/helper.py:127-139]()
- [imperative/python/megengine/distributed/helper.py:40-95]()
- [imperative/python/test/integration/test_param_pack.py:16-63]()

## Distributed Launcher

MegEngine provides a `launcher` decorator to simplify distributed job setup:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Launcher as dist.launcher
    participant P0 as Process 0 (Master)
    participant P1 as Process 1
    participant Server as Distributed Server
    
    User->>Launcher: @dist.launcher(n_gpus=N)
    Launcher->>P0: Create process for rank 0
    Launcher->>P1: Create process for rank 1
    
    P0->>Server: Create server
    P0->>P0: init_process_group(rank=0)
    P1->>P1: init_process_group(rank=1)
    P1->>Server: Connect to server
    
    P0->>P0: Execute user function
    P1->>P1: Execute user function
    
    P0-->>Launcher: Return result
    P1-->>Launcher: Return result
    Launcher-->>User: Return results list
```

The launcher:
1. Creates N processes (one per GPU)
2. Sets up a server on the master process (rank 0)
3. Initializes each process with the appropriate rank
4. Runs the user's function on each process
5. Collects and returns results from all processes

Sources:
- [imperative/python/megengine/distributed/launcher.py:20-178]()

## Example Usage

Here's a typical pattern for using distributed training in MegEngine:

```python
import megengine.distributed as dist
from megengine.autodiff import GradManager

@dist.launcher(n_gpus=8)
def train():
    # Initialize model
    model = MyModel()
    
    # Broadcast model parameters to ensure consistency
    dist.bcast_list_(model.parameters())
    
    # Set up optimizer
    optimizer = SGD(model.parameters(), lr=0.01)
    
    # Create grad manager with allreduce callback
    gm = GradManager()
    gm.attach(
        model.parameters(),
        callbacks=[dist.make_allreduce_cb("mean")]
    )
    
    # Training loop
    for epoch in range(epochs):
        for batch in dataloader:
            data, target = batch
            with gm:
                logits = model(data)
                loss = F.loss.cross_entropy(logits, target)
                gm.backward(loss)
            optimizer.step()
            optimizer.clear_grad()
```

### Synchronous Batch Normalization

For consistent learning across devices, MegEngine provides `SyncBatchNorm`, which synchronizes batch statistics across processes:

```mermaid
graph TB
    BN["BatchNorm (per device)"] -->|"Local statistics"| SBN["SyncBatchNorm"]
    SBN -->|"all_reduce_sum()"| GlobalStats["Global statistics"]
    GlobalStats --> NormalizedOutput["Normalized output (consistent)"]
```

Sources:
- [imperative/python/test/unit/module/test_batchnorm.py:22-76]()

## Performance Considerations

1. **Parameter Packing Threshold**: Control the `_param_pack_thd` value in `AllreduceCallback` based on your network characteristics:
   ```python
   allreduce_cb = dist.make_allreduce_cb("mean")
   allreduce_cb._param_pack_thd = 1024 * 1024  # 1MB threshold
   ```

2. **Reduction Method**: Choose between "sum" and "mean" based on your needs:
   - "mean": Numerically stable but may affect learning rate scaling
   - "sum": Preserves gradient magnitude but requires learning rate scaling

3. **Backend Selection**: Performance varies across hardware:
   - NVIDIA GPUs: Use "nccl" backend
   - AMD GPUs: Use "rccl" backend

4. **Group Barrier**: Use `group_barrier()` to synchronize processes when needed:
   ```python
   # Ensure all processes complete a critical operation
   dist.group_barrier()
   ```

Sources:
- [imperative/python/megengine/distributed/helper.py:234-236]()
- [imperative/python/test/integration/test_param_pack.py:31-35]()
- [imperative/python/megengine/distributed/group.py:245-251]()

---

# Page: Process Groups and Communication

# Process Groups and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dnn/src/atlas/param_pack/opr_impl.h](dnn/src/atlas/param_pack/opr_impl.h)
- [dnn/test/atlas/param_pack.cpp](dnn/test/atlas/param_pack.cpp)
- [imperative/python/megengine/autodiff/grad_manager.py](imperative/python/megengine/autodiff/grad_manager.py)
- [imperative/python/megengine/core/autodiff/grad.py](imperative/python/megengine/core/autodiff/grad.py)
- [imperative/python/megengine/distributed/__init__.py](imperative/python/megengine/distributed/__init__.py)
- [imperative/python/megengine/distributed/functional.py](imperative/python/megengine/distributed/functional.py)
- [imperative/python/megengine/distributed/group.py](imperative/python/megengine/distributed/group.py)
- [imperative/python/megengine/distributed/helper.py](imperative/python/megengine/distributed/helper.py)
- [imperative/python/megengine/distributed/launcher.py](imperative/python/megengine/distributed/launcher.py)
- [imperative/python/megengine/distributed/server.py](imperative/python/megengine/distributed/server.py)
- [imperative/python/megengine/jit/partial_tracing.py](imperative/python/megengine/jit/partial_tracing.py)
- [imperative/python/megengine/utils/future.py](imperative/python/megengine/utils/future.py)
- [imperative/python/src/grad.cpp](imperative/python/src/grad.cpp)
- [imperative/python/src/grad.h](imperative/python/src/grad.h)
- [imperative/python/src/grad_override.cpp](imperative/python/src/grad_override.cpp)
- [imperative/python/test/integration/test_param_pack.py](imperative/python/test/integration/test_param_pack.py)
- [imperative/python/test/integration/test_xla_dist_training.py](imperative/python/test/integration/test_xla_dist_training.py)
- [imperative/python/test/unit/core/test_autodiff.py](imperative/python/test/unit/core/test_autodiff.py)
- [imperative/python/test/unit/distributed/test_distributed.py](imperative/python/test/unit/distributed/test_distributed.py)
- [imperative/python/test/unit/functional/test_functional_distributed.py](imperative/python/test/unit/functional/test_functional_distributed.py)
- [imperative/python/test/unit/module/test_batchnorm.py](imperative/python/test/unit/module/test_batchnorm.py)
- [imperative/python/test/unit/xla/test_xla_training.py](imperative/python/test/unit/xla/test_xla_training.py)
- [imperative/src/impl/transformations/scalar.cpp](imperative/src/impl/transformations/scalar.cpp)
- [imperative/src/include/megbrain/imperative/transformations/scalar.h](imperative/src/include/megbrain/imperative/transformations/scalar.h)
- [src/opr-mm/impl/megray_helper.cpp](src/opr-mm/impl/megray_helper.cpp)

</details>



This document explains the distributed training infrastructure in MegEngine, focusing on process group management and communication primitives. It covers how multiple processes are organized into groups, how they communicate with each other, and how gradients are synchronized during distributed training. For more information about gradient management specifically, see [Gradient Management](#6.2).

## Introduction to Process Groups

In MegEngine, distributed training is organized using "process groups" - collections of processes that can participate in collective communication operations. Each process in a group is assigned a unique rank (starting from 0), with rank 0 typically serving as the root process for operations that require a coordinator.

```mermaid
flowchart TD
    subgraph "Process Group Hierarchy"
        WORLD["WORLD (Global Group)"] 
        Group1["Custom Group 1"] 
        Group2["Custom Group 2"]
        
        WORLD --- Rank0["Rank 0\nProcess"]
        WORLD --- Rank1["Rank 1\nProcess"]
        WORLD --- Rank2["Rank 2\nProcess"]
        WORLD --- Rank3["Rank 3\nProcess"]
        
        Group1 -.-> Rank0
        Group1 -.-> Rank2
        
        Group2 -.-> Rank1
        Group2 -.-> Rank3
    end
```

Sources:
- [imperative/python/megengine/distributed/group.py]()
- [imperative/python/megengine/distributed/__init__.py]()

## Group Initialization and Management

### Initialization Process

Before performing any distributed operations, a process group must be initialized using `init_process_group()`. This function sets up the communication backend and establishes connections between processes.

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Init as "init_process_group()"
    participant Client as "Client"
    participant Server as "Server"
    
    App->>Init: Call with master_ip, port, world_size, rank, device
    Init->>Client: Create Client(master_ip, port)
    Client->>Server: Connect to server
    Server->>Client: Return mm_server_port
    Init->>App: Initialize StaticData and WORLD group
    
    Note over App,Server: After initialization, processes can communicate
```

Key parameters for initialization:
- `master_ip`: IP address of the master node (where rank 0 is located)
- `port`: Port for communication server
- `world_size`: Total number of processes in the distributed job
- `rank`: Current process rank (0 to world_size-1)
- `device`: Device ID to bind this process to
- `backend`: Communication backend (e.g., "nccl" for NVIDIA GPUs, "rccl" for AMD GPUs)

Example usage:

```python
dist.init_process_group(
    master_ip="192.168.1.100",
    port=23456,
    world_size=8,
    rank=current_rank,
    device=local_gpu_id,
    backend="nccl"
)
```

Sources:
- [imperative/python/megengine/distributed/group.py:101-164]()
- [imperative/python/megengine/distributed/launcher.py:38-50]()

### Group Class and WORLD Group

The `Group` class represents a collection of processes that can communicate with each other. The default group, `WORLD`, includes all processes in the job.

```mermaid
classDiagram
    class Group {
        +proc_ranks: list
        +stream: int
        +size(): int
        +key(): string
        +rank(): int
        +comp_node(): string
        +is_single_machine(): bool
        +reset(proc_ranks)
        +check(proc_ranks)
    }
    
    class WORLD {
        Default group with all processes
    }
    
    WORLD --|> Group
```

Custom groups can be created to perform operations on a subset of processes:

```python
# Create a group with ranks 0 and 2
custom_group = dist.new_group([0, 2])

# Perform an operation only within this group
if dist.get_rank() in [0, 2]:
    result = dist.all_reduce_sum(tensor, group=custom_group)
```

Sources:
- [imperative/python/megengine/distributed/group.py:30-93]()
- [imperative/python/megengine/distributed/group.py:95]()
- [imperative/python/megengine/distributed/group.py:240-242]()

## Communication Primitives

MegEngine provides several collective communication operations that allow processes to exchange data efficiently.

```mermaid
flowchart LR
    subgraph "Communication Primitives"
        direction TB
        
        subgraph "Point-to-Point"
            P2P1["remote_send"]
            P2P2["remote_recv"]
        end
        
        subgraph "Collective Operations"
            direction TB
            
            subgraph "Root-based"
                RB1["broadcast"]
                RB2["reduce_sum"] 
                RB3["gather"]
                RB4["scatter"]
            end
            
            subgraph "All-processes"
                AP1["all_reduce_sum"]
                AP2["all_reduce_max"]
                AP3["all_reduce_min"]
                AP4["all_gather"]
                AP5["reduce_scatter_sum"]
                AP6["all_to_all"]
            end
        end
    end
```

### Key Communication Operations

| Operation | Description | Root Process Role |
|-----------|-------------|-------------------|
| `broadcast` | Send tensor from root to all processes | Sends data |
| `reduce_sum` | Reduce tensors with sum across processes to root | Receives result |
| `all_reduce_sum/max/min` | Reduce tensors across all processes with specified operation | No special role |
| `all_gather` | Each process sends a tensor, all receive concatenated result | No special role |
| `scatter` | Split tensor at root and distribute parts | Sends data |
| `gather` | Collect tensors from all processes to root | Receives data |
| `reduce_scatter_sum` | Reduce tensors and scatter the result | No special role |
| `all_to_all` | Each process scatters and gathers data | No special role |
| `remote_send/recv` | Point-to-point communication | Sender/receiver |

Example usage:

```python
# All-reduce example
x = megengine.tensor([dist.get_rank()])
result = dist.all_reduce_sum(x)  # Result contains sum of ranks on all processes

# Broadcast example (from rank 0 to all)
if dist.get_rank() == 0:
    x = megengine.tensor([100])
else:
    x = megengine.tensor([0])
result = dist.broadcast(x)  # All processes now have tensor([100])
```

Sources:
- [imperative/python/megengine/distributed/functional.py:141-178]()
- [imperative/python/megengine/distributed/functional.py:201-244]()
- [imperative/python/megengine/distributed/functional.py:254-309]()
- [imperative/python/megengine/distributed/functional.py:312-367]()
- [imperative/python/megengine/distributed/functional.py:370-422]()

### Implementation Architecture

Communication operations are built on top of low-level backends like NCCL (for NVIDIA GPUs) or RCCL (for AMD GPUs).

```mermaid
flowchart TB
    User["User Code"] --> FunctionalAPI["Distributed Functional API"]
    FunctionalAPI --> CollectiveComm["CollectiveComm Operator"]
    CollectiveComm --> MegRay["MegRay Communication Layer"]
    MegRay --> Backends["Backend Implementations\n(NCCL, RCCL, etc.)"]
```

Sources:
- [imperative/python/megengine/distributed/functional.py:44-67]()
- [src/opr-mm/impl/megray_helper.cpp:87-119]()

## Distributed Launch and Execution

### Launcher Decorator

MegEngine provides a `launcher` decorator that simplifies the process of creating and managing distributed processes:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Launcher as "dist.launcher"
    participant Process as "Multiple Processes"
    participant ProcGroup as "Process Group"
    
    User->>Launcher: @dist.launcher(n_gpus=N)
    User->>Launcher: worker_function()
    Launcher->>Process: Spawn N processes
    Process->>ProcGroup: Initialize process group
    Process->>Process: Execute worker_function
    Process->>Launcher: Return results
    Launcher->>User: Collect and return results
```

Example usage:

```python
@dist.launcher(n_gpus=4)
def worker():
    rank = dist.get_rank()
    world_size = dist.get_world_size()
    
    # Create model and optimizer
    model = Model()
    optimizer = SGD(model.parameters(), lr=0.01)
    
    # Training loop
    for epoch in range(epochs):
        # Process data and update model
        # ...
    
    return rank_specific_result

# Call the worker function
results = worker()  # List of results from each process
```

Sources:
- [imperative/python/megengine/distributed/launcher.py:60-178]()

### Server-Client Architecture

Behind the scenes, distributed communication is facilitated by a server-client architecture:

```mermaid
flowchart TB
    subgraph "Master Node"
        Server["Server\n- XML-RPC Server\n- MM Server"]
    end
    
    subgraph "Process 0"
        Client0["Client\n- connect()\n- group_barrier()\n- user_get/set()"]
    end
    
    subgraph "Process 1"
        Client1["Client\n- connect()\n- group_barrier()\n- user_get/set()"]
    end
    
    subgraph "Process N"
        ClientN["Client\n- connect()\n- group_barrier()\n- user_get/set()"]
    end
    
    Server <--> Client0
    Server <--> Client1
    Server <--> ClientN
```

The server provides several key services:
- Process synchronization via barriers
- Value sharing between processes
- Tracer and gradient state coordination

Sources:
- [imperative/python/megengine/distributed/server.py:15-151]()
- [imperative/python/megengine/distributed/server.py:199-299]()

## Gradient Synchronization

One of the most important aspects of distributed training is synchronizing gradients across processes. MegEngine provides the `AllreduceCallback` mechanism for efficient gradient synchronization.

```mermaid
flowchart TB
    subgraph "Gradient Synchronization Process"
        direction TB
        GM["GradManager"] --> |"Compute gradients"| CB["AllreduceCallback"]
        CB --> |"1. Group by dtype"| Pack["Parameter Packing"]
        Pack --> |"2. Pack if size > threshold"| AR["All-reduce Operation"]
        AR --> |"3. Unpack results"| CB
        CB --> |"Return synchronized gradients"| GM
    end
```

### AllreduceCallback and Parameter Packing

To optimize communication performance, `AllreduceCallback` implements parameter packing, which fuses multiple small tensors into larger ones before communication:

```python
# Create an AllreduceCallback with parameter packing
gm = ad.GradManager()
allreduce_cb = dist.make_allreduce_cb("mean")
gm.attach(model.parameters(), callbacks=[allreduce_cb])

# During backward pass
with gm:
    loss = model(x, y)
    gm.backward(loss)  # Gradients will be automatically all-reduced
```

The callback:
1. Collects gradients during backward pass
2. Groups them by data type
3. Packs parameters of the same type if total size exceeds threshold
4. Performs single all-reduce operation on packed parameters
5. Unpacks results and distributes to original parameters

Sources:
- [imperative/python/megengine/distributed/helper.py:208-301]()
- [imperative/python/megengine/autodiff/grad_manager.py:116-118]()

### Parameter Pack Operations

MegEngine provides specialized operators for parameter packing and unpacking:

```mermaid
flowchart LR
    subgraph "Parameter Pack Operations"
        Pack["param_pack_concat()"]
        Split["param_pack_split()"]
        
        Params["Multiple\nParameters"] --> Pack
        Pack --> |"Packed Tensor"| AllReduce["all_reduce_sum()"]
        AllReduce --> Split
        Split --> |"Multiple\nGradients"| Params
    end
```

Sources:
- [imperative/python/megengine/distributed/helper.py:40-105]()
- [imperative/python/megengine/distributed/helper.py:127-138]()

## Synchronization Utilities

MegEngine provides several utilities for synchronizing processes during distributed training.

### Group Barrier

The `group_barrier()` function blocks until all processes in a group reach the barrier, ensuring synchronization:

```python
# Perform some work
# ...

# Wait for all processes to reach this point
dist.group_barrier()

# Continue with synchronized execution
# ...
```

Sources:
- [imperative/python/megengine/distributed/group.py:245-251]()
- [imperative/python/megengine/distributed/server.py:92-109]()

### Synchronized Decorator

The `synchronized` decorator ensures a function is executed synchronously across all processes:

```python
@dist.synchronized
def load_shared_model(path):
    # This will execute on all processes in order
    model = load_model(path)
    return model
```

This is particularly useful for operations that should be completed by all processes before continuing, like model loading or metric computation.

Sources:
- [imperative/python/megengine/distributed/helper.py:155-169]()

## Best Practices for Distributed Training

1. **Use Parameter Packing for Efficiency**: The `AllreduceCallback` with parameter packing significantly improves communication efficiency.

2. **Proper Synchronization**: Use `group_barrier()` and `@synchronized` decorator to ensure proper synchronization between processes.

3. **Custom Groups for Flexibility**: Create custom groups for operations that only need to involve a subset of processes.

4. **Efficient Data Loading**: Ensure each process works on different portions of the data to maximize parallelism.

5. **Check Single-Machine Optimization**: Use `is_single_machine()` to optimize for single-machine multi-GPU training.

Sources:
- [imperative/python/megengine/distributed/helper.py:208-301]()
- [imperative/python/megengine/distributed/group.py:82-92]()

## Conclusion

MegEngine's distributed training system provides a comprehensive set of tools for managing process groups and communication in distributed settings. The system is built on a client-server architecture and supports various communication primitives, making it suitable for both single-machine multi-GPU training and multi-machine distributed training.

---

# Page: Gradient Management

# Gradient Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dnn/src/atlas/param_pack/opr_impl.h](dnn/src/atlas/param_pack/opr_impl.h)
- [dnn/test/atlas/param_pack.cpp](dnn/test/atlas/param_pack.cpp)
- [imperative/python/megengine/autodiff/grad_manager.py](imperative/python/megengine/autodiff/grad_manager.py)
- [imperative/python/megengine/core/autodiff/grad.py](imperative/python/megengine/core/autodiff/grad.py)
- [imperative/python/megengine/distributed/__init__.py](imperative/python/megengine/distributed/__init__.py)
- [imperative/python/megengine/distributed/functional.py](imperative/python/megengine/distributed/functional.py)
- [imperative/python/megengine/distributed/group.py](imperative/python/megengine/distributed/group.py)
- [imperative/python/megengine/distributed/helper.py](imperative/python/megengine/distributed/helper.py)
- [imperative/python/megengine/distributed/launcher.py](imperative/python/megengine/distributed/launcher.py)
- [imperative/python/megengine/distributed/server.py](imperative/python/megengine/distributed/server.py)
- [imperative/python/megengine/jit/partial_tracing.py](imperative/python/megengine/jit/partial_tracing.py)
- [imperative/python/megengine/utils/future.py](imperative/python/megengine/utils/future.py)
- [imperative/python/src/grad.cpp](imperative/python/src/grad.cpp)
- [imperative/python/src/grad.h](imperative/python/src/grad.h)
- [imperative/python/src/grad_override.cpp](imperative/python/src/grad_override.cpp)
- [imperative/python/test/integration/test_param_pack.py](imperative/python/test/integration/test_param_pack.py)
- [imperative/python/test/integration/test_xla_dist_training.py](imperative/python/test/integration/test_xla_dist_training.py)
- [imperative/python/test/unit/core/test_autodiff.py](imperative/python/test/unit/core/test_autodiff.py)
- [imperative/python/test/unit/distributed/test_distributed.py](imperative/python/test/unit/distributed/test_distributed.py)
- [imperative/python/test/unit/functional/test_functional_distributed.py](imperative/python/test/unit/functional/test_functional_distributed.py)
- [imperative/python/test/unit/module/test_batchnorm.py](imperative/python/test/unit/module/test_batchnorm.py)
- [imperative/python/test/unit/xla/test_xla_training.py](imperative/python/test/unit/xla/test_xla_training.py)
- [imperative/src/impl/transformations/scalar.cpp](imperative/src/impl/transformations/scalar.cpp)
- [imperative/src/include/megbrain/imperative/transformations/scalar.h](imperative/src/include/megbrain/imperative/transformations/scalar.h)
- [src/opr-mm/impl/megray_helper.cpp](src/opr-mm/impl/megray_helper.cpp)

</details>



This document explains the gradient management system in MegEngine, which is responsible for computing, synchronizing, and processing gradients during neural network training, with particular focus on distributed training environments. For optimization algorithms that use these gradients, see [Optimization](#5).

## Overview of Gradient Management

The gradient management system in MegEngine provides a framework for:
1. Computing gradients through automatic differentiation
2. Synchronizing gradients across devices in distributed environments 
3. Applying custom gradient processing operations (like gradient clipping)
4. Optimizing communication performance for distributed scenarios

The system is designed around a central component called `GradManager` that acts as the main interface for users to manage gradient computation, with specialized callbacks for handling distributed training scenarios.

```mermaid
graph TD
    subgraph "Gradient Management Components"
        GradManager["GradManager\nCore gradient tracking"]
        Grad["Grad\nAutomatic differentiation engine"]
        AllreduceCallback["AllreduceCallback\nDistributed gradient processing"]
        
        GradManager -->|"uses"| Grad
        GradManager -->|"supports"| AllreduceCallback
        AllreduceCallback -->|"optimizes with"| TensorFusion["Tensor Fusion\nPacking small gradients"]
    end
    
    subgraph "Related Systems"
        DistributedTraining["Distributed Training"]
        CollectiveComm["Collective Communication"]
    end
    
    AllreduceCallback -->|"synchronizes via"| CollectiveComm
    CollectiveComm -->|"enables"| DistributedTraining
```

Sources:
- [imperative/python/megengine/autodiff/grad_manager.py:30-118]()
- [imperative/python/megengine/distributed/helper.py:208-301]()

## GradManager: Core Gradient Tracking System

The `GradManager` class provides a high-level interface for gradient computation. It tracks operations on attached tensors and allows for computing gradients through automatic differentiation.

### Key Concepts

1. **Attaching Tensors**: Before computing gradients with respect to a tensor, you must first attach it to a `GradManager` instance using the `attach` method.

2. **Recording Operations**: The `record` method (or entering a context using `with`) starts recording operations on attached tensors.

3. **Backward Propagation**: The `backward` method computes gradients of specified outputs with respect to attached inputs.

4. **Gradient Callbacks**: Custom gradient processing can be applied through callbacks registered during attachment.

```mermaid
sequenceDiagram
    participant User
    participant GradManager
    participant Tensor
    participant Grad
    
    User->>GradManager: GradManager()
    User->>GradManager: attach(tensor, callbacks)
    GradManager->>Tensor: Mark for gradient tracking
    User->>GradManager: record() or with context
    GradManager->>Grad: __enter__()
    Note over Grad: Start recording operations
    User->>Tensor: Forward computation (y = f(x))
    User->>GradManager: backward(loss)
    GradManager->>Grad: __call__(outputs, output_grads)
    Grad->>Tensor: Compute gradients
    Note over Tensor: tensor.grad contains gradient
    loop For each callback
        GradManager->>Tensor: Apply callback(tensor, grad)
    end
```

### Basic Usage Example

```python
# Create a GradManager
gm = GradManager()

# Attach tensors for which you want gradients
gm.attach(model.parameters())

# Use in training loop
with gm:  # Equivalent to gm.record()
    output = model(input_data)
    loss = loss_fn(output, target)
    gm.backward(loss)  # Compute gradients

# Access gradients through .grad attribute
for param in model.parameters():
    print(param.grad)  # Contains the gradient
```

Sources:
- [imperative/python/megengine/autodiff/grad_manager.py:118-168]()
- [imperative/python/megengine/core/autodiff/grad.py:22-76]()
- [imperative/python/test/unit/core/test_autodiff.py:77-99]()

## Distributed Gradient Management

In distributed training, gradients need to be synchronized across multiple devices or nodes. MegEngine provides specialized tools to handle this efficiently.

### AllreduceCallback for Distributed Gradients

The `AllreduceCallback` class (aliased as `make_allreduce_cb`) is a crucial component for distributed gradient management. It:

1. Collects gradients during backward propagation
2. Optionally applies tensor fusion to optimize communication
3. Performs all-reduce operations to synchronize gradients across devices
4. Returns synchronized gradients back to each device

```python
import megengine.distributed as dist
from megengine.autodiff import GradManager

# Create callback for distributed gradient synchronization
allreduce_cb = dist.make_allreduce_cb("mean")  # or "sum"

# Attach to GradManager with the callback
gm = GradManager()
gm.attach(model.parameters(), callbacks=[allreduce_cb])

# Use in training loop
with gm:
    output = model(input_data)
    loss = loss_fn(output, target)
    gm.backward(loss)  # Gradients will be automatically synchronized
```

### Tensor Fusion Optimization

To reduce communication overhead, `AllreduceCallback` implements tensor fusion, which packs small tensors together before performing all-reduce operations:

```mermaid
flowchart TB
    subgraph "Tensor Fusion Process"
        direction TB
        
        Gradients1["Gradients\nDevice 1"] 
        Gradients2["Gradients\nDevice 2"]
        
        Pack1["Pack small gradients\ninto single tensor"]
        Pack2["Pack small gradients\ninto single tensor"]
        
        AllReduce["All-reduce\noperation"]
        
        Unpack1["Unpack fused tensor\nback to individual gradients"]
        Unpack2["Unpack fused tensor\nback to individual gradients"]
        
        Synchronized1["Synchronized Gradients\nDevice 1"]
        Synchronized2["Synchronized Gradients\nDevice 2"]
        
        Gradients1 --> Pack1
        Gradients2 --> Pack2
        
        Pack1 --> AllReduce
        Pack2 --> AllReduce
        
        AllReduce --> Unpack1
        AllReduce --> Unpack2
        
        Unpack1 --> Synchronized1
        Unpack2 --> Synchronized2
    end
```

This optimization is controlled by the `_param_pack_thd` parameter in `AllreduceCallback`, which determines the maximum size of packed tensors. The default threshold is set to 10 MB.

Sources:
- [imperative/python/megengine/distributed/helper.py:208-301]()
- [imperative/python/megengine/distributed/functional.py:370-422]()
- [imperative/python/test/integration/test_param_pack.py:29-63]()

## Gradient Synchronization Mechanisms

### All-Reduce Operation

The most common operation for gradient synchronization is `all_reduce_sum`, which performs element-wise summation of tensors across all devices:

```python
# Synchronize gradients across devices
synchronized_grad = dist.all_reduce_sum(local_grad)

# For mean reduction
if reduce_method == "mean":
    synchronized_grad /= group.size
```

### Parameter Packing Functions

For efficient communication, MegEngine provides parameter packing utilities:

1. `param_pack_concat`: Concatenates multiple tensors into a single tensor
2. `param_pack_split`: Splits a packed tensor back into individual tensors

```python
# Inside AllreduceCallback's tensor fusion implementation
def pack_allreduce_split(pack_list, shapes, group, reduce_method):
    # Create offsets for packing tensors
    offsets_val = get_offsets(shapes)
    offsets = Tensor(offsets_val)
    
    # Pack gradients into a single tensor
    packed_grads = param_pack_concat(pack_list, offsets, offsets_val)
    
    # Perform all-reduce operation
    packed_grads = all_reduce_sum(packed_grads, group)
    if reduce_method == "mean":
        packed_grads /= group.size
    
    # Split back to individual gradients
    grads = param_pack_split(packed_grads, offsets_val, shapes)
    return grads
```

Sources:
- [imperative/python/megengine/distributed/helper.py:127-138]()
- [imperative/python/megengine/distributed/functional.py:40-97]()
- [imperative/python/test/unit/distributed/test_distributed.py:175-188]()

## Integration with Training Pipeline

### Basic Training Loop

Here's how gradient management integrates with a typical training loop:

```python
# Initialize components
model = Model()
optimizer = SGD(model.parameters(), lr=0.01)
gm = GradManager()
gm.attach(model.parameters())

# Training loop
for epoch in range(num_epochs):
    for data, target in dataloader:
        optimizer.clear_grad()
        
        with gm:
            output = model(data)
            loss = loss_function(output, target)
            gm.backward(loss)
        
        optimizer.step()
```

### Distributed Training Integration

For distributed training, the gradient management system integrates with the launcher and process groups:

```python
@dist.launcher(n_gpus=8)
def train_func():
    # Create distributed callback
    allreduce_cb = dist.make_allreduce_cb("mean")
    
    # Setup model and optimizer
    model = Model()
    gm = GradManager()
    gm.attach(model.parameters(), callbacks=[allreduce_cb])
    optimizer = SGD(model.parameters(), lr=0.01)
    
    # Training loop
    for epoch in range(num_epochs):
        for data, target in dataloader:
            optimizer.clear_grad()
            with gm:
                output = model(data)
                loss = loss_function(output, target)
                gm.backward(loss)
            optimizer.step()
```

When integrated with distributed training, `AllreduceCallback` automatically handles gradient synchronization, making the training process transparent to users.

Sources:
- [imperative/python/megengine/distributed/launcher.py:60-178]()
- [imperative/python/test/unit/module/test_batchnorm.py:19-48]()
- [imperative/python/test/unit/distributed/test_distributed.py:29-64]()

## Advanced Features and Best Practices

### Custom Gradient Processing

The callback mechanism of `GradManager` allows for arbitrary gradient processing:

```python
# Custom gradient processor that clips gradients
def clip_gradients(param, grad):
    return F.clip(grad, -1.0, 1.0)

# Apply both clipping and all-reduce
gm = GradManager()
gm.attach(model.parameters(), callbacks=[
    clip_gradients,
    dist.make_allreduce_cb("mean")
])
```

When multiple callbacks are attached, they're applied in sequence, with each callback receiving the output of the previous one.

### Optimizing Performance

1. **Adjust Tensor Fusion Threshold**: The `_param_pack_thd` parameter in `AllreduceCallback` can be tuned based on model size and network performance:

   ```python
   # For larger parameter packing (reduces communication frequency)
   allreduce_cb = dist.make_allreduce_cb("mean")
   allreduce_cb._param_pack_thd = 50 * 1024 * 1024  # 50MB threshold
   ```

2. **Select Appropriate Backend**: Different backends (NCCL, RCCL, etc.) may have different performance characteristics:

   ```python
   # Override the distributed backend
   with dist.override_backend("nccl"):
       # Operations will use NCCL backend
       synchronized_grad = dist.all_reduce_sum(local_grad)
   ```

3. **Use Stream Management**: For CUDA devices, you can specify streams to overlap computation and communication:

   ```python
   # Perform all-reduce on a specific CUDA stream
   synchronized_grad = dist.all_reduce_sum(local_grad, device="gpu0:1")
   ```

Sources:
- [imperative/python/megengine/distributed/helper.py:234-238]()
- [imperative/python/megengine/distributed/group.py:94-101]()
- [imperative/python/test/integration/test_param_pack.py:33-45]()

## Summary

MegEngine's gradient management system provides a flexible and efficient framework for computing and synchronizing gradients across distributed environments. The `GradManager` class, combined with specialized callbacks like `AllreduceCallback`, enables seamless integration of distributed training into standard training loops.

Key features include:
- Easy-to-use interface for gradient computation
- Flexible callback mechanism for custom gradient processing
- Efficient synchronization of gradients in distributed settings
- Performance optimizations like tensor fusion for large-scale training

By understanding and properly utilizing these components, you can build efficient and scalable distributed training pipelines with MegEngine.

---

# Page: JIT and Tracing

# JIT and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/core/tensor/megbrain_graph.py](imperative/python/megengine/core/tensor/megbrain_graph.py)
- [imperative/python/megengine/jit/__init__.py](imperative/python/megengine/jit/__init__.py)
- [imperative/python/megengine/jit/tracing.py](imperative/python/megengine/jit/tracing.py)
- [imperative/python/megengine/tensor.py](imperative/python/megengine/tensor.py)
- [imperative/python/megengine/traced_module/__init__.py](imperative/python/megengine/traced_module/__init__.py)
- [imperative/python/megengine/traced_module/checker.py](imperative/python/megengine/traced_module/checker.py)
- [imperative/python/megengine/traced_module/expr.py](imperative/python/megengine/traced_module/expr.py)
- [imperative/python/megengine/traced_module/module_tracer.py](imperative/python/megengine/traced_module/module_tracer.py)
- [imperative/python/megengine/traced_module/node.py](imperative/python/megengine/traced_module/node.py)
- [imperative/python/megengine/traced_module/pytree.py](imperative/python/megengine/traced_module/pytree.py)
- [imperative/python/megengine/traced_module/serialization.py](imperative/python/megengine/traced_module/serialization.py)
- [imperative/python/megengine/traced_module/tm_config.py](imperative/python/megengine/traced_module/tm_config.py)
- [imperative/python/megengine/traced_module/traced_module.py](imperative/python/megengine/traced_module/traced_module.py)
- [imperative/python/megengine/traced_module/utils.py](imperative/python/megengine/traced_module/utils.py)
- [imperative/python/megengine/utils/comp_graph_tools.py](imperative/python/megengine/utils/comp_graph_tools.py)
- [imperative/python/src/graph_rt.cpp](imperative/python/src/graph_rt.cpp)
- [imperative/python/src/graph_rt.h](imperative/python/src/graph_rt.h)
- [imperative/python/src/module_trace.h](imperative/python/src/module_trace.h)
- [imperative/python/src/tensor.cpp](imperative/python/src/tensor.cpp)
- [imperative/python/src/tensor.h](imperative/python/src/tensor.h)
- [imperative/python/test/unit/core/test_megbrain_graph.py](imperative/python/test/unit/core/test_megbrain_graph.py)
- [imperative/python/test/unit/core/test_serialization.py](imperative/python/test/unit/core/test_serialization.py)
- [imperative/python/test/unit/core/test_tensor_wrapper.py](imperative/python/test/unit/core/test_tensor_wrapper.py)
- [imperative/python/test/unit/jit/test_tracing.py](imperative/python/test/unit/jit/test_tracing.py)
- [imperative/python/test/unit/traced_module/test_modification.py](imperative/python/test/unit/traced_module/test_modification.py)
- [imperative/python/test/unit/traced_module/test_qat_module.py](imperative/python/test/unit/traced_module/test_qat_module.py)
- [imperative/python/test/unit/traced_module/test_serialization.py](imperative/python/test/unit/traced_module/test_serialization.py)
- [imperative/python/test/unit/traced_module/test_trace_module.py](imperative/python/test/unit/traced_module/test_trace_module.py)

</details>



This document explains MegEngine's Just-In-Time (JIT) compilation and tracing system, which allows for capturing and optimizing the execution of Python functions and modules into efficient computation graphs. JIT tracing is essential for improving performance, enabling various optimizations, and preparing models for deployment.

## Introduction to JIT and Tracing

MegEngine's JIT and tracing system provides a way to convert imperative (eager) execution into optimized graph-based execution. When a function is traced, its operations are recorded rather than immediately executed, allowing the system to analyze and optimize the entire computation graph.

The core functionality is implemented through the `trace` decorator, which can be applied to functions to enable tracing capabilities:

```python
from megengine.jit import trace

@trace(symbolic=True)
def my_function(x):
    return x * 2 + 1
```

When a traced function is called, the system records the operations, builds a computation graph, and can apply various optimizations before executing the actual computation.

Sources: 
- [imperative/python/megengine/jit/tracing.py:96-221]()
- [imperative/python/megengine/jit/__init__.py:1-8]()

## Tracing System Architecture

```mermaid
flowchart TB
    subgraph "Tracing API"
        trace["trace decorator"]
        exclude["exclude_from_trace()"]
        is_tracing["is_tracing()"]
    end

    subgraph "Execution Backends"
        normal["Normal Execution"]
        without_host["Without Host Execution"]
        imperative["Imperative Runtime"]
        graph["Computing Graph"]
    end

    subgraph "Optimization"
        graphOpt["Graph Optimization"]
        memOpt["Memory Optimization"]
        DTR["Dynamic Tensor Release"]
    end

    subgraph "Serialization"
        dump["dump()"]
        GraphInference["GraphInference"]
    end

    trace --> active_trace
    active_trace --> normal
    active_trace --> without_host
    normal --> graph
    without_host --> graph
    graph --> graphOpt
    graph --> memOpt
    graph --> DTR
    graph --> dump
    dump --> GraphInference
    exclude --> skip_tracing
    skip_tracing --> active_trace
```

Sources:
- [imperative/python/megengine/jit/tracing.py:64-72]()
- [imperative/python/megengine/jit/tracing.py:75-89]()
- [imperative/python/megengine/jit/tracing.py:96-221]()
- [imperative/python/megengine/utils/comp_graph_tools.py:19-27]()

## The `trace` Class

The `trace` class is the central component that handles JIT tracing in MegEngine. It's implemented as a decorator that can be applied to Python functions to enable tracing functionality.

### Core Configuration Options

The `trace` decorator accepts several configuration parameters to control tracing behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `symbolic` | bool | False | Whether to apply symbolic execution for tracing |
| `capture_as_const` | bool | False | Capture global vars or closures as const values |
| `record_only` | bool | False | If True, won't run even if the function is called |
| `sublinear_memory_config` | SublinearMemoryConfig | None | Configuration for sublinear memory optimization |
| `dtr_config` | DTRConfig | None | Configuration for DTR sublinear memory optimization |
| `profiling` | bool | False | Whether to profile compiled trace |
| `opt_level` | int | 2 | Optimization level for compiling trace |
| `graph_opt_config` | GraphOptimizationConfig | None | Configuration for graph optimization |
| `symbolic_shape` | bool | True | Whether to use symbolic shape for tracing |
| `without_host` | bool | False | Execution strategy for non-first invocations |
| `imperative` | bool | False | Whether to use imperative runtime for execution |

These options provide fine-grained control over how the tracing process works and how the resulting computation graph is optimized and executed.

Sources:
- [imperative/python/megengine/jit/tracing.py:128-142]()

### Tracing State Management

The tracing system maintains global state to track the active tracing context:

- `active_trace`: A global variable that references the currently active trace
- `skip_tracing`: Controls whether operations should be excluded from the trace
- `is_tracing()`: A function that checks if tracing is currently active

```python
# Check if we're currently in a tracing context
if is_tracing():
    # Do something special for tracing
    ...
else:
    # Regular execution
    ...

# Exclude a section of code from tracing
with exclude_from_trace():
    # This code won't be traced
    intermediate_result = expensive_computation()
```

Sources:
- [imperative/python/megengine/jit/tracing.py:64-72]()
- [imperative/python/megengine/jit/tracing.py:75-89]()

## Tracing Execution Flow

The execution flow of a traced function varies depending on the configuration options. There are three main execution paths:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Trace as "trace decorator"
    participant Context as "Tracing Context"
    participant EvalTrans as "Eval Transformation"
    participant SymbolTrans as "Symbol Transformation"
    participant Graph as "Computing Graph"
    
    User->>Trace: Call traced function
    Trace->>Context: Enter tracing context
    
    alt symbolic=True
        Context->>SymbolTrans: Enable symbolic execution
        Note over SymbolTrans: Captures operation graph<br>without executing computations
    else symbolic=False
        Context->>EvalTrans: Enable evaluation transformation
        Note over EvalTrans: Records operations<br>while executing them
    end
    
    Context->>User: Execute function body
    User->>Context: Operations are recorded
    Context->>Trace: Exit tracing context
    
    alt first_call
        Trace->>Graph: Compile graph
    end
    
    alt without_host=True
        Graph->>Graph: Execute without Python host code
    else without_host=False
        User->>Graph: Execute with Python host code
    end
    
    Graph->>User: Return results
```

Sources:
- [imperative/python/megengine/jit/tracing.py:349-355]()
- [imperative/python/megengine/jit/tracing.py:357-387]()
- [imperative/python/megengine/jit/tracing.py:389-502]()
- [imperative/python/megengine/jit/tracing.py:504-751]()

### Normal Tracing

In normal tracing mode (`without_host=False`), the traced function is executed normally, but operations are recorded to build a computation graph. On subsequent calls, the function body is still executed, but operations can be optimized.

The key steps in normal tracing are:
1. Set up the tracing environment
2. Execute the function while recording operations
3. Process inputs and outputs
4. Build and optimize the computation graph

Sources:
- [imperative/python/megengine/jit/tracing.py:357-387]()

### Without Host Tracing

In without-host mode (`without_host=True`), the function body is only executed on the first call to build the computation graph. On subsequent calls, the Python host code is bypassed, and the computation graph is executed directly.

There are two variants of without-host tracing:
1. **Standard without-host**: Traces a specific function
2. **Overall without-host**: Captures an entire training step including forward, backward, and parameter updates

Without-host tracing offers better performance since it avoids Python interpreter overhead after the first call, but it has less flexibility.

Sources:
- [imperative/python/megengine/jit/tracing.py:389-502]()
- [imperative/python/megengine/jit/tracing.py:504-751]()

## Graph Optimization

Once a computation graph is built through tracing, various optimizations can be applied to improve performance and memory usage.

### Optimization Levels

The `opt_level` parameter (default: 2) controls the level of optimization applied:

- **Level 0**: No optimizations
- **Level 1**: Basic optimizations (fusion of simple operations)
- **Level 2**: Advanced optimizations (operator fusion, memory planning, etc.)

### Memory Optimization

Memory optimization is critical for large models that might otherwise exceed available device memory:

1. **Sublinear Memory Optimization**: Reduces peak memory usage by strategically recomputing some intermediate results instead of storing them
2. **DTR (Dynamic Tensor Release)**: Dynamically releases tensor memory when it's no longer needed

These optimizations can be configured using the `sublinear_memory_config` and `dtr_config` parameters.

Sources:
- [imperative/python/megengine/jit/tracing.py:152-203]()
- [imperative/python/src/graph_rt.cpp:524-544]()

## Serialization and Deployment

Traced functions can be serialized for deployment using the `dump` method. This creates a binary representation of the computation graph that can be loaded and executed without the original Python code.

The serialization process includes:
1. Capturing the computation graph
2. Applying inference optimizations
3. Serializing to a binary format

```python
@trace(symbolic=True, capture_as_const=True)
def my_function(x):
    return x * 2 + 1

# Execute the function once to trace it
input_tensor = mge.tensor([1.0])
my_function(input_tensor)

# Dump the traced function to a file
with open("my_function.mge", "wb") as f:
    my_function.dump(f)

# Load and execute the function
from megengine.utils.comp_graph_tools import GraphInference
model = GraphInference("my_function.mge")
result = model.run(input_tensor)
```

Sources:
- [imperative/python/megengine/core/tensor/megbrain_graph.py:369-436]()
- [imperative/python/megengine/utils/comp_graph_tools.py:314-348]()

## TracedModule System

For more complex models, MegEngine provides the `TracedModule` system, which extends tracing capabilities to entire modules.

```mermaid
classDiagram
    class TracedModule {
        +graph: InternalGraph
        +forward()
        +dump()
        +apply()
    }
    
    class InternalGraph {
        +nodes(): List[Node]
        +_exprs: List[Expr]
        +inputs: List[Node]
        +outputs: List[Node]
    }
    
    class Node {
        +expr: Expr
        +users: List[Expr]
        +name: str
        +qualname: str
    }
    
    class TensorNode {
        +_shape: Tuple[int]
        +_dtype: numpy.dtype
        +_value: Tensor
    }
    
    class ModuleNode {
        +module_type: Type[Module]
        +owner: Module
    }
    
    class Expr {
        +inputs: List[Node]
        +outputs: List[Node]
        +const_val: List[Any]
        +arg_def: TreeDef
        +out_def: TreeDef
    }
    
    TracedModule *-- InternalGraph
    InternalGraph *-- "many" Node
    InternalGraph *-- "many" Expr
    Node <|-- TensorNode
    Node <|-- ModuleNode
    Expr --> "many" Node : inputs/outputs
```

The TracedModule system captures the structure of a module's forward method in an `InternalGraph`, which consists of `Node` objects (representing tensors and modules) and `Expr` objects (representing operations).

Sources:
- [imperative/python/megengine/traced_module/traced_module.py:496-535]()
- [imperative/python/megengine/traced_module/node.py:21-62]()
- [imperative/python/megengine/traced_module/expr.py:89-186]()

## Conclusion

MegEngine's JIT and tracing system provides powerful capabilities for optimizing and deploying deep learning models. By capturing computation as a graph instead of imperative operations, it enables:

1. Significant performance improvements through various optimizations
2. Reduced memory usage through memory planning and tensor reuse
3. Serialization for deployment on various platforms

The system offers flexibility through different tracing modes and configuration options, allowing users to balance performance, flexibility, and ease of use.

Sources:
- [imperative/python/megengine/jit/tracing.py:96-221]()
- [imperative/python/megengine/jit/__init__.py:1-8]()
- [imperative/python/megengine/traced_module/__init__.py:1-25]()

---

# Page: JIT Tracing

# JIT Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/core/tensor/megbrain_graph.py](imperative/python/megengine/core/tensor/megbrain_graph.py)
- [imperative/python/megengine/jit/__init__.py](imperative/python/megengine/jit/__init__.py)
- [imperative/python/megengine/jit/tracing.py](imperative/python/megengine/jit/tracing.py)
- [imperative/python/megengine/tensor.py](imperative/python/megengine/tensor.py)
- [imperative/python/megengine/traced_module/serialization.py](imperative/python/megengine/traced_module/serialization.py)
- [imperative/python/megengine/utils/comp_graph_tools.py](imperative/python/megengine/utils/comp_graph_tools.py)
- [imperative/python/src/graph_rt.cpp](imperative/python/src/graph_rt.cpp)
- [imperative/python/src/graph_rt.h](imperative/python/src/graph_rt.h)
- [imperative/python/src/tensor.cpp](imperative/python/src/tensor.cpp)
- [imperative/python/src/tensor.h](imperative/python/src/tensor.h)
- [imperative/python/test/unit/core/test_megbrain_graph.py](imperative/python/test/unit/core/test_megbrain_graph.py)
- [imperative/python/test/unit/core/test_serialization.py](imperative/python/test/unit/core/test_serialization.py)
- [imperative/python/test/unit/core/test_tensor_wrapper.py](imperative/python/test/unit/core/test_tensor_wrapper.py)
- [imperative/python/test/unit/jit/test_tracing.py](imperative/python/test/unit/jit/test_tracing.py)

</details>



## Purpose and Scope

JIT (Just-In-Time) Tracing in MegEngine is a mechanism that records operations during function execution, converts them into an optimized computational graph, and provides accelerated execution on subsequent calls. It bridges the imperative programming style (which is easier to use and debug) with the efficiency of graph-based execution.

For information about higher-level abstractions built on top of JIT Tracing, see [TracedModule System](#7.2).

## System Architecture

JIT Tracing sits at a strategic position within the MegEngine architecture, connecting the Python frontend with the computing graph backend:

```mermaid
graph TB
    subgraph "Python Frontend"
        JIT["JIT Tracing\nimperative/python/megengine/jit"]
        TensorAPI["Tensor API\nimperative/python/megengine/tensor.py"]
        FunctionalAPI["Functional API"]
    end
    
    subgraph "Core Engine"
        Tensor["Tensor System\nimperative/python/src/tensor.cpp"]
        Interpreter["Interpreter\nimperative/src/impl/interpreter"]
        Transform["Transformation Manager"]
    end
    
    subgraph "Backend"
        CompGraph["Computing Graph\nsrc/core/include/megbrain/graph/cg.h"]
        GraphOpt["Graph Optimization\nsrc/gopt/impl"]
    end
    
    JIT --> TensorAPI
    JIT --> Tensor
    FunctionalAPI --> JIT
    
    Tensor --> Transform
    Transform --> Interpreter
    
    JIT --> CompGraph
    CompGraph --> GraphOpt
```

The core JIT tracing functionality is implemented by the `trace` class in the `tracing.py` file, which is the main entry point for users.

Sources:
- [imperative/python/megengine/jit/tracing.py](imperative/python/megengine/jit/tracing.py)
- [imperative/python/src/tensor.cpp](imperative/python/src/tensor.cpp)

## Tracing Process

JIT Tracing works by recording tensor operations during a function's execution and creating a computational graph that can be optimized and executed efficiently:

```mermaid
sequenceDiagram
    participant UserCode as "User Code"
    participant Trace as "trace Decorator"
    participant Tensor as "Tensor System"
    participant Recorder as "Trace Recorder"
    participant Graph as "Computing Graph"
    
    UserCode->>Trace: Call decorated function
    activate Trace
    Trace->>Recorder: trace.enter()
    Trace->>UserCode: Execute function
    
    loop For each operation
        UserCode->>Tensor: Perform tensor operation
        Tensor->>Recorder: Record operation
    end
    
    UserCode->>Trace: Return result
    Trace->>Recorder: trace.exit()
    Recorder->>Graph: Build computation graph
    Trace->>UserCode: Return result
    deactivate Trace
    
    Note over UserCode,Graph: Subsequent calls
    
    UserCode->>Trace: Call function again
    activate Trace
    alt If trace compiled
        Trace->>Graph: Execute compiled graph
        Graph->>UserCode: Return result
    else If not compiled
        Trace->>UserCode: Repeat tracing process
    end
    deactivate Trace
```

The `trace` decorator manages the entire process through three main methods:
- `trace_normal`: Standard execution mode that records operations during function execution
- `trace_without_host`: Execution mode that eliminates Python overhead after first call
- `trace_without_host_overall`: Advanced mode that captures entire training steps

Sources:
- [imperative/python/megengine/jit/tracing.py:362-387](imperative/python/megengine/jit/tracing.py:362-387) - `trace_normal` method
- [imperative/python/megengine/jit/tracing.py:389-502](imperative/python/megengine/jit/tracing.py:389-502) - `trace_without_host` method
- [imperative/python/megengine/jit/tracing.py:504-751](imperative/python/megengine/jit/tracing.py:504-751) - `trace_without_host_overall` method

## Basic Usage

The primary way to use JIT Tracing is through the `trace` decorator:

```python
from megengine.jit import trace
from megengine import tensor

@trace(symbolic=True)
def my_function(x, y):
    return x * y + x

# First call traces the function
result = my_function(tensor([1, 2]), tensor([3, 4]))

# Subsequent calls use the optimized graph
result = my_function(tensor([5, 6]), tensor([7, 8]))
```

The `trace` decorator can be applied with various configuration options to control its behavior:

```python
# Simple usage with default settings
@trace
def simple_function(x):
    return x * 2

# With configuration options
@trace(symbolic=True, opt_level=2)
def optimized_function(x):
    return x * 2
```

Sources:
- [imperative/python/megengine/jit/tracing.py:96-221](imperative/python/megengine/jit/tracing.py:96-221) - `trace` class definition
- [imperative/python/test/unit/jit/test_tracing.py:33-58](imperative/python/test/unit/jit/test_tracing.py:33-58) - Basic usage tests

## Configuration Options

The `trace` decorator accepts a wide range of parameters to control tracing behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `symbolic` | bool | False | Whether to use symbolic execution for tracing |
| `capture_as_const` | bool | False | Whether to capture global vars as constants |
| `record_only` | bool | False | Whether to only record operations without execution |
| `sublinear_memory_config` | SublinearMemoryConfig | None | Configuration for sublinear memory optimization |
| `dtr_config` | DTRConfig | None | Configuration for Dynamic Tensor Rematerialization |
| `profiling` | bool | False | Whether to profile compiled trace |
| `opt_level` | int | 2 | Optimization level for compiled trace |
| `graph_opt_config` | GraphOptimizationConfig | None | Configuration for graph optimization |
| `symbolic_shape` | bool | True | Whether to use symbolic shape for tracing |
| `without_host` | bool | False | Whether to run Python code only on first call |
| `imperative` | bool | False | Whether to use imperative runtime for execution |

Sources:
- [imperative/python/megengine/jit/tracing.py:128-143](imperative/python/megengine/jit/tracing.py:128-143) - `trace` constructor parameters
- [imperative/python/megengine/jit/tracing.py:152-221](imperative/python/megengine/jit/tracing.py:152-221) - Configuration handling

## Execution Modes

JIT tracing supports several execution modes that offer different tradeoffs:

### Normal Mode (Default)

The default mode records operations during function execution and uses the optimized graph on subsequent calls, while still executing the Python function:

```python
@trace()
def my_function(x):
    print("This will run on every call")
    return x * 2
```

### Symbolic Mode

Symbolic mode uses symbolic placeholders during tracing rather than actual data values, making the trace more generalizable:

```python
@trace(symbolic=True)
def my_function(x):
    return x * 2
```

### Without Host Mode

Without host mode eliminates Python overhead after the first call by only executing the compiled graph:

```python
@trace(without_host=True)
def my_function(x):
    print("This will only run on the first call")
    return x * 2
```

Sources:
- [imperative/python/megengine/jit/tracing.py:349-356](imperative/python/megengine/jit/tracing.py:349-356) - Mode selection
- [imperative/python/megengine/jit/tracing.py:212-221](imperative/python/megengine/jit/tracing.py:212-221) - Trace configuration

## Advanced Features

### Excluding Code from Tracing

Use the `exclude_from_trace` context manager to prevent specific sections of code from being traced:

```python
from megengine.jit import trace, exclude_from_trace

@trace(symbolic=True)
def my_function(x):
    # This will be traced
    y = x * 2
    
    with exclude_from_trace():
        # This will not be traced
        print("Current value:", y.numpy())
        
    # This will be traced again
    return y + 1
```

This is useful for debugging, visualization, or operations that should not be part of the final computation graph.

Sources:
- [imperative/python/megengine/jit/tracing.py:75-89](imperative/python/megengine/jit/tracing.py:75-89) - `exclude_from_trace` implementation
- [imperative/python/test/unit/jit/test_tracing.py:110-126](imperative/python/test/unit/jit/test_tracing.py:110-126) - Usage examples

### Memory Optimization

MegEngine provides specialized memory optimization techniques for JIT-traced functions:

#### Sublinear Memory Optimization

Reduces memory usage by recomputing some intermediate results instead of storing them:

```python
from megengine.jit import trace, SublinearMemoryConfig

config = SublinearMemoryConfig(
    lb_memory_mb=4096,           # Lower bound memory in MB
    genetic_nr_iter=30,          # Number of iterations for genetic algorithm
    genetic_pool_size=500,       # Pool size for genetic algorithm
    thresh_nr_try=10,            # Number of tries for threshold algorithm
    num_worker=4                 # Number of workers
)

@trace(sublinear_memory_config=config)
def my_function(x):
    return x * 2
```

#### DTR (Dynamic Tensor Rematerialization)

Dynamically manages tensor materialization to balance memory usage and computation:

```python
from megengine.jit import trace, DTRConfig

config = DTRConfig(
    eviction_threshold=0.8,      # Memory eviction threshold
    evictee_minimum_size=10,     # Minimum size for eviction candidates
    recomp_memory_factor=0.0,    # Recomputation memory factor
    recomp_time_factor=1.0       # Recomputation time factor
)

@trace(dtr_config=config)
def my_function(x):
    return x * 2
```

Sources:
- [imperative/python/megengine/jit/tracing.py:160-174](imperative/python/megengine/jit/tracing.py:160-174) - DTR configuration
- [imperative/python/megengine/jit/tracing.py:183-199](imperative/python/megengine/jit/tracing.py:183-199) - Sublinear memory configuration

### Graph Optimization

Control how the computational graph is optimized with `GraphOptimizationConfig`:

```python
from megengine.jit import trace, GraphOptimizationConfig

config = GraphOptimizationConfig(
    jit_fuse_dimshuffle=True,    # Whether to fuse dimshuffle operations
    jit_fuse_reduce=False        # Whether to fuse reduce operations
)

@trace(graph_opt_config=config, opt_level=2)
def my_function(x):
    return x * 2
```

The optimization level (`opt_level`) ranges from 0 (minimal optimization) to 2 (full optimization).

Sources:
- [imperative/python/megengine/jit/tracing.py:174-182](imperative/python/megengine/jit/tracing.py:174-182) - Graph optimization configuration
- [imperative/python/test/unit/jit/test_tracing.py:354-410](imperative/python/test/unit/jit/test_tracing.py:354-410) - Optimization examples

## Model Serialization

JIT Tracing enables model serialization for deployment or transfer:

```python
@trace(symbolic=True, capture_as_const=True)
def my_function(x):
    return x * 2

# First trace the function
my_function(tensor([1, 2, 3]))

# Dump the traced model to a file
import io
file = io.BytesIO()
my_function.dump(file)
```

The dumped model can be loaded for inference:

```python
from megengine.utils.comp_graph_tools import GraphInference

# Load the dumped model
file.seek(0)
infer_cg = GraphInference(file)

# Run inference
result = infer_cg.run(tensor([4, 5, 6]))
```

Sources:
- [imperative/python/test/unit/jit/test_tracing.py:204-254](imperative/python/test/unit/jit/test_tracing.py:204-254) - Serialization tests
- [imperative/python/megengine/core/tensor/megbrain_graph.py:369-512](imperative/python/megengine/core/tensor/megbrain_graph.py:369-512) - `dump_graph` implementation

## Implementation Details

```mermaid
graph TB
    subgraph "Python Interface"
        TraceDecorator["trace Decorator\njit/tracing.py"]
        ExcludeContext["exclude_from_trace\nContext Manager"]
    end
    
    subgraph "C++ Core Interface"
        TraceCore["Trace C++ Object\nimperative_rt.core2.Trace"]
        MarkerFuncs["Marker Functions\nget_marked_input/output_tensor"]
    end
    
    subgraph "Tensor Operations"
        TensorOps["Tensor Operations\ntensor.py"]
        ApplyFunc["apply Function\nimperative_rt.core2"]
        TensorReset["Tensor._reset Method"]
    end
    
    subgraph "Computation Graph"
        CGWrapper["GraphInference\ncomp_graph_tools.py"]
        CG["Computing Graph\ngraph_rt.cpp"]
    end
    
    TraceDecorator --> TraceCore
    TraceDecorator --> ExcludeContext
    
    TraceCore --> MarkerFuncs
    MarkerFuncs --> TensorOps
    
    TensorOps --> ApplyFunc
    TensorOps --> TensorReset
    
    TraceCore --> CG
    CG --> CGWrapper
```

The core implementation of JIT Tracing involves several key components:

1. The `trace` class wraps a user function and manages the tracing process
2. The C++ `Trace` object records operations and builds the computational graph
3. Tensor operations are intercepted and recorded through the `apply` function
4. Tensor input/output are marked using special marker functions
5. The resulting computation graph is optimized and compiled for efficient execution

Sources:
- [imperative/python/megengine/jit/tracing.py:96-221](imperative/python/megengine/jit/tracing.py:96-221) - `trace` class
- [imperative/python/src/tensor.cpp:97-157](imperative/python/src/tensor.cpp:97-157) - `py_apply` function
- [imperative/python/src/graph_rt.cpp:240-260](imperative/python/src/graph_rt.cpp:240-260) - ComputingGraph class

## Troubleshooting

### Common Tracing Errors

Tracing errors typically occur when the function behavior changes between calls:

1. **Operator Mismatch**: Using different operations in subsequent calls
2. **Tensor Value Mismatch**: Unexpected tensor value differences
3. **Control Flow Changes**: Different control flow paths being taken
4. **Shape Inconsistencies**: Input tensors with different shapes

The `TraceError` exception will be raised in these cases with a message indicating the specific issue.

Sources:
- [imperative/python/test/unit/jit/test_tracing.py:500-572](imperative/python/test/unit/jit/test_tracing.py:500-572) - Tracing error tests

### Performance Considerations

To optimize performance with JIT Tracing:

1. **Function Granularity**: Trace larger functions that are called frequently for best results
2. **Memory Usage**: Use memory optimization options for large models
3. **Optimization Level**: Higher levels improve performance but increase compilation time
4. **Symbolic Mode**: Use symbolic mode for more robust tracing

Sources:
- [imperative/python/test/unit/jit/test_tracing.py:339-352](imperative/python/test/unit/jit/test_tracing.py:339-352) - Profiling tests
- [imperative/python/megengine/jit/tracing.py:217-220](imperative/python/megengine/jit/tracing.py:217-220) - Profiling configuration

## Related Pages

- For information about the TracedModule system, see [TracedModule System](#7.2)
- For information about the Computing Graph system, see [Computing Graph System](#3.3)
- For information about Graph Optimization, see [Graph Optimization for Inference](#5.1)

Sources:
- [imperative/python/megengine/jit/__init__.py](imperative/python/megengine/jit/__init__.py)
- [imperative/python/megengine/core/tensor/megbrain_graph.py](imperative/python/megengine/core/tensor/megbrain_graph.py)

---

# Page: TracedModule System

# TracedModule System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/traced_module/__init__.py](imperative/python/megengine/traced_module/__init__.py)
- [imperative/python/megengine/traced_module/checker.py](imperative/python/megengine/traced_module/checker.py)
- [imperative/python/megengine/traced_module/expr.py](imperative/python/megengine/traced_module/expr.py)
- [imperative/python/megengine/traced_module/module_tracer.py](imperative/python/megengine/traced_module/module_tracer.py)
- [imperative/python/megengine/traced_module/node.py](imperative/python/megengine/traced_module/node.py)
- [imperative/python/megengine/traced_module/pytree.py](imperative/python/megengine/traced_module/pytree.py)
- [imperative/python/megengine/traced_module/tm_config.py](imperative/python/megengine/traced_module/tm_config.py)
- [imperative/python/megengine/traced_module/traced_module.py](imperative/python/megengine/traced_module/traced_module.py)
- [imperative/python/megengine/traced_module/utils.py](imperative/python/megengine/traced_module/utils.py)
- [imperative/python/src/module_trace.h](imperative/python/src/module_trace.h)
- [imperative/python/test/unit/traced_module/test_modification.py](imperative/python/test/unit/traced_module/test_modification.py)
- [imperative/python/test/unit/traced_module/test_qat_module.py](imperative/python/test/unit/traced_module/test_qat_module.py)
- [imperative/python/test/unit/traced_module/test_serialization.py](imperative/python/test/unit/traced_module/test_serialization.py)
- [imperative/python/test/unit/traced_module/test_trace_module.py](imperative/python/test/unit/traced_module/test_trace_module.py)

</details>



The TracedModule system in MegEngine provides a powerful framework for capturing, analyzing, and modifying the computation graph of neural network modules. It serves as a bridge between the imperative execution mode and the symbolic graph representation, enabling advanced operations like graph inspection, modification, optimization, and serialization.

This document covers the TracedModule system architecture, core concepts, and usage patterns. For information about JIT tracing, see [JIT Tracing](#7.1).

## System Overview

The TracedModule system captures the execution flow of a Module's forward method and represents it as an inspectable and modifiable graph structure. This enables powerful capabilities like model analysis, surgery, and optimization.

```mermaid
flowchart TD
    subgraph "TracedModule System"
        trace["trace_module()"] --> |"Creates"| TM["TracedModule"]
        TM --> |"Contains"| Graph["InternalGraph"]
        Graph --> |"Composed of"| Nodes["Nodes (TensorNode, ModuleNode)"]
        Graph --> |"Composed of"| Exprs["Expressions (CallFunction, CallMethod, etc.)"]
        TM --> |"Executes"| Forward["Forward pass with graph"]
        Graph --> |"Can be"| Modified["Modified (insert, replace, delete)"]
        Graph --> |"Can be"| Inspected["Inspected (query, filter)"]
        TM --> |"Can be"| Serialized["Serialized (pickle)"]
        TM --> |"Can be"| Flattened["Flattened (inline submodules)"]
    end
    
    Module["Module"] --> trace
    Inputs["Input Tensors"] --> trace
    TM --> Output["Output Tensors"]
```

Sources: [imperative/python/megengine/traced_module/traced_module.py](imperative/python/megengine/traced_module/traced_module.py), [imperative/python/megengine/traced_module/__init__.py](imperative/python/megengine/traced_module/__init__.py)

## Core Components

### TracedModule Class

The `TracedModule` class wraps a regular Module and stores its computation graph. It behaves like a normal Module (can be used for forward passes) but provides additional capabilities for graph inspection and modification.

```mermaid
classDiagram
    class TracedModule {
        +graph: InternalGraph
        +argdef_graph_map: Dict
        +argdef_outdef_map: Dict
        +_is_top: bool
        +forward(*args, **kwargs)
        +flatten()
        +load_state_dict()
    }
    
    TracedModule --|> Module
    TracedModule --* InternalGraph
```

Sources: [imperative/python/megengine/traced_module/traced_module.py](imperative/python/megengine/traced_module/traced_module.py)

### InternalGraph Class

The `InternalGraph` class represents the computation graph of a Module's forward method. It stores expressions, inputs, outputs, and provides methods for graph manipulation.

```python
# Example of a simple InternalGraph representation
"""
MyModule.Graph (self, x) {
    %2:     linear = getattr(self, "linear") -> (Linear)
    %3:     param = getattr(self, "param") -> (Tensor)
    %4:     add_out = x.__add__(param, )
    %5:     linear_out = linear(add_out, )
    %6:     relu_out = nn.relu(linear_out, )
    return relu_out
}
"""
```

Sources: [imperative/python/megengine/traced_module/traced_module.py:487-528](imperative/python/megengine/traced_module/traced_module.py:487-528)

### Nodes and Expressions

The graph is composed of two primary elements:

1. **Nodes**: Represent variables in the computation
   - **TensorNode**: Represents Tensor objects
   - **ModuleNode**: Represents Module objects

2. **Expressions (Expr)**: Represent operations performed on nodes
   - **CallFunction**: Function calls (e.g., `F.relu`)
   - **CallMethod**: Method calls (e.g., tensor addition with `__add__`)
   - **Apply**: OpDef applications
   - **GetAttr**: Attribute access (e.g., retrieving a submodule)
   - **Input**: Graph inputs
   - **Constant**: Constant values

```mermaid
classDiagram
    class Node {
        +expr: Expr
        +users: List[Expr]
        +name: str
        +qualname: str
        +top_graph: InternalGraph
    }
    
    class TensorNode {
        +shape: Tuple[int]
        +dtype: numpy.dtype
        +qparams: QParams
        +value: Tensor
    }
    
    class ModuleNode {
        +module_type: Type[Module]
        +owner: Module
    }
    
    class Expr {
        +inputs: List[Node]
        +outputs: List[Node]
        +const_val: List[Any]
        +top_graph: InternalGraph
    }
    
    class CallFunction {
        +func: Callable
        +set_args_kwargs(*args, **kwargs)
    }
    
    class CallMethod {
        +method: str
        +set_args_kwargs(*args, **kwargs)
    }
    
    class Apply {
        +opdef: OpDef
    }
    
    class GetAttr {
        +name: str
    }
    
    class Input {
        +name: str
    }
    
    class Constant {
        +value: Any
    }
    
    Node <|-- TensorNode
    Node <|-- ModuleNode
    Expr <|-- CallFunction
    Expr <|-- CallMethod
    Expr <|-- Apply
    Expr <|-- GetAttr
    Expr <|-- Input
    Expr <|-- Constant
```

Sources: [imperative/python/megengine/traced_module/node.py](imperative/python/megengine/traced_module/node.py), [imperative/python/megengine/traced_module/expr.py](imperative/python/megengine/traced_module/expr.py)

## Tracing Process

The tracing process creates a TracedModule from a regular Module by:

1. Creating a new TracedModule instance
2. Setting up the tracing environment
3. Running a forward pass with the provided inputs
4. Recording operations and constructing the graph
5. Restoring the normal execution environment

```mermaid
sequenceDiagram
    participant User
    participant TM as trace_module
    participant Module
    participant Tracer as module_tracer
    participant Graph as InternalGraph
    
    User->>TM: trace_module(module, *inputs)
    TM->>TM: Create TracedModule
    TM->>Tracer: set_active_module_tracer
    TM->>Tracer: set_module_tracing()
    TM->>Module: Call forward(*inputs)
    
    loop For each operation
        Module->>Tracer: Record operation
        Tracer->>Graph: Create Node/Expr
    end
    
    TM->>Tracer: unset_module_tracing()
    TM->>Tracer: set_active_module_tracer(None)
    TM->>User: Return TracedModule
```

The core of the tracing mechanism uses Python hooks and wrappers to intercept operations during the forward pass:

1. Tensor methods are patched with wrappers
2. Function calls are intercepted
3. Module calls are recorded
4. Apply operations (OpDef) are captured

Sources: [imperative/python/megengine/traced_module/traced_module.py](imperative/python/megengine/traced_module/traced_module.py), [imperative/python/megengine/traced_module/module_tracer.py](imperative/python/megengine/traced_module/module_tracer.py)

## Graph Inspection and Modification

The TracedModule system provides several ways to inspect and modify the graph:

### Inspection

```python
# Get expressions by type
relu_expr = graph.get_function_by_type(F.relu).as_unique()

# Get nodes by module type
conv_node = graph.get_module_by_type(M.Conv2d).as_unique()

# Get expressions by method name
add_expr = graph.get_method_by_type("__add__").as_unique()

# Get nodes by name
node = graph.get_node_by_name("linear").as_unique()
```

### Modification

The system supports several types of graph modifications:

1. **Node Replacement**: Replace one node with another
   ```python
   # Replace a relu output with a negation
   relu_out = graph.get_function_by_type(F.relu).as_unique().outputs[0]
   with graph.insert_exprs():
       neg_out = F.neg(relu_out)
   graph.replace_node({relu_out: neg_out})
   graph.compile()
   ```

2. **Input/Output Modification**: Add or change graph inputs/outputs
   ```python
   # Add a new input node
   new_input = graph.add_input_node(shape=(1, 3, 224, 224), name="data")
   
   # Add a new output
   graph.add_output_node(new_input)
   ```

3. **Expression Insertion**: Insert new expressions into the graph
   ```python
   # Insert expressions after a specific point
   with graph.insert_exprs(some_expr):
       new_output = some_function(some_input)
   ```

4. **Graph Flattening**: Inline submodule graphs
   ```python
   # Flatten the graph (inline all submodules)
   flattened_module = traced_module.flatten()
   ```

Sources: [imperative/python/test/unit/traced_module/test_modification.py](imperative/python/test/unit/traced_module/test_modification.py)

## PyTree System

The TracedModule system uses a PyTree mechanism for handling complex data structures during tracing. This allows it to properly trace operations involving nested data structures like lists, dictionaries, and tuples.

```mermaid
flowchart TD
    Data["Complex Data Structure"] --> |"tree_flatten()"| Flattened["Flattened List + TreeDef"]
    Flattened --> |"Processing"| ProcessedFlat["Processed Flattened List"]
    ProcessedFlat --> |"TreeDef.unflatten()"| Reconstructed["Reconstructed Data Structure"]
```

The PyTree system consists of:

1. **tree_flatten**: Flattens a nested structure into a list and a TreeDef
2. **TreeDef**: Captures the structure of the nested data
3. **unflatten**: Reconstructs the original structure using a list and a TreeDef

This enables the TracedModule system to handle complex inputs and outputs while maintaining their structure.

Sources: [imperative/python/megengine/traced_module/pytree.py](imperative/python/megengine/traced_module/pytree.py)

## Serialization

The TracedModule system supports serialization through Python's pickle mechanism:

```python
import pickle

# Serialize
with open("model.tracedmodule", "wb") as f:
    pickle.dump(traced_module, f)

# Deserialize
with open("model.tracedmodule", "rb") as f:
    loaded_module = pickle.load(f)
```

The serialization process handles:
1. Node and Expression structures
2. Module parameters and buffers
3. Graph structure and relationships
4. PyTree definitions for inputs/outputs

Custom loaders can be registered to modify the graph during loading:

```python
from megengine.traced_module.serialization import register_functional_loader

@register_functional_loader(("megengine.functional.nn", "conv2d"))
def conv2d_loader(expr):
    # Modify the expression during loading
    pass
```

Sources: [imperative/python/test/unit/traced_module/test_serialization.py](imperative/python/test/unit/traced_module/test_serialization.py)

## Use Cases and Examples

### Basic Tracing

```python
import megengine.functional as F
import megengine.module as M
from megengine import Tensor
from megengine.traced_module import trace_module

class MyModule(M.Module):
    def __init__(self):
        super().__init__()
        self.linear = M.Linear(10, 5)
        
    def forward(self, x):
        return F.relu(self.linear(x))

# Create and trace the module
module = MyModule()
input_tensor = Tensor(np.random.random((1, 10)))
traced_module = trace_module(module, input_tensor)

# Use the traced module
output = traced_module(input_tensor)

# Examine the graph
print(traced_module.graph)
```

### Graph Modification

```python
# Get the graph
graph = traced_module.graph

# Find the relu operation
relu_expr = graph.get_function_by_type(F.relu).as_unique()
relu_out = relu_expr.outputs[0]

# Insert a negation operation
with graph.insert_exprs():
    neg_out = F.neg(relu_out)

# Replace the relu output with the negation output
graph.replace_node({relu_out: neg_out})

# Compile the modified graph
graph.compile()

# Use the modified module
modified_output = traced_module(input_tensor)
```

### Model Surgery

```python
# Add a new operation at the end of the computation
graph = traced_module.graph
out_node = graph.outputs[0]

# Create and add a new module
setattr(traced_module, "post_process", M.Elemwise("MUL"))

# Insert the new operation
with graph.insert_exprs():
    # 'self' refers to the module node in the graph
    new_out = self.post_process(out_node, 2.0)

# Replace the output with the new output
graph.replace_node({out_node: new_out})
graph.compile()
```

Sources: [imperative/python/test/unit/traced_module/test_trace_module.py](imperative/python/test/unit/traced_module/test_trace_module.py), [imperative/python/test/unit/traced_module/test_modification.py](imperative/python/test/unit/traced_module/test_modification.py)

## Integration with Other Systems

The TracedModule system integrates with other MegEngine subsystems:

1. **Quantization**: Supports quantization-aware training modules
2. **Optimization**: Graphs can be optimized using MegEngine's graph optimizers
3. **Deployment**: Traced modules can be converted to other formats for deployment
4. **JIT Tracing**: Complements the JIT tracing system for performance optimization

```mermaid
flowchart LR
    TM["TracedModule"] <--> QAT["Quantization-Aware Training"]
    TM <--> Opt["Graph Optimization"]
    TM <--> JIT["JIT Tracing"]
    TM --> Deployment["Model Deployment"]
```

Sources: [imperative/python/test/unit/traced_module/test_qat_module.py](imperative/python/test/unit/traced_module/test_qat_module.py)

## Conclusion

The TracedModule system provides powerful capabilities for working with neural network models in MegEngine. It bridges the gap between imperative execution and symbolic graph representation, enabling advanced use cases like model analysis, surgery, optimization, and serialization.

By using the TracedModule system, developers can:
1. Inspect and understand the computation flow of models
2. Modify models in ways not possible with regular modules
3. Optimize models for specific hardware or constraints
4. Serialize models for deployment or sharing

This makes the TracedModule system a core tool for advanced model development and optimization in MegEngine.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [cmake/cpp_redis.cmake](cmake/cpp_redis.cmake)
- [cmake/gflags.cmake](cmake/gflags.cmake)
- [dnn/src/CMakeLists.txt](dnn/src/CMakeLists.txt)
- [dnn/test/CMakeLists.txt](dnn/test/CMakeLists.txt)
- [imperative/CMakeLists.txt](imperative/CMakeLists.txt)
- [imperative/python/megengine/tools/mge](imperative/python/megengine/tools/mge)
- [imperative/python/requires-test.txt](imperative/python/requires-test.txt)
- [imperative/python/setup.py](imperative/python/setup.py)
- [imperative/python/test/run.sh](imperative/python/test/run.sh)
- [imperative/python/test/unit/utils/test_utils.py](imperative/python/test/unit/utils/test_utils.py)
- [imperative/src/impl/utils/base64.cpp](imperative/src/impl/utils/base64.cpp)
- [imperative/src/include/megbrain/imperative/utils/base64.h](imperative/src/include/megbrain/imperative/utils/base64.h)
- [imperative/test/CMakeLists.txt](imperative/test/CMakeLists.txt)
- [lite/CMakeLists.txt](lite/CMakeLists.txt)
- [lite/example/c_example/CMakeLists.txt](lite/example/c_example/CMakeLists.txt)
- [lite/example/cpp_example/CMakeLists.txt](lite/example/cpp_example/CMakeLists.txt)
- [lite/load_and_run/CMakeLists.txt](lite/load_and_run/CMakeLists.txt)
- [lite/test/CMakeLists.txt](lite/test/CMakeLists.txt)
- [scripts/cmake-build/BUILD_README.md](scripts/cmake-build/BUILD_README.md)
- [scripts/whl/BUILD_PYTHON_WHL_README.md](scripts/whl/BUILD_PYTHON_WHL_README.md)
- [scripts/whl/macos/macos_build_whl.sh](scripts/whl/macos/macos_build_whl.sh)
- [scripts/whl/macos/macos_whl_env_prepare.sh](scripts/whl/macos/macos_whl_env_prepare.sh)
- [scripts/whl/manylinux2014/Dockerfile](scripts/whl/manylinux2014/Dockerfile)
- [scripts/whl/manylinux2014/Dockerfile_aarch64](scripts/whl/manylinux2014/Dockerfile_aarch64)
- [scripts/whl/manylinux2014/Dockerfile_aarch64_ubuntu2004](scripts/whl/manylinux2014/Dockerfile_aarch64_ubuntu2004)
- [scripts/whl/manylinux2014/build_image.sh](scripts/whl/manylinux2014/build_image.sh)
- [scripts/whl/manylinux2014/build_wheel_common.sh](scripts/whl/manylinux2014/build_wheel_common.sh)
- [scripts/whl/manylinux2014/do_build_common.sh](scripts/whl/manylinux2014/do_build_common.sh)
- [scripts/whl/manylinux2014/init_image.sh](scripts/whl/manylinux2014/init_image.sh)
- [scripts/whl/manylinux2014/init_ubuntu2004.sh](scripts/whl/manylinux2014/init_ubuntu2004.sh)
- [scripts/whl/utils/utils.sh](scripts/whl/utils/utils.sh)
- [scripts/whl/windows/windows_build_whl.sh](scripts/whl/windows/windows_build_whl.sh)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/megbrain_build_config.h.in](src/megbrain_build_config.h.in)
- [src/opr/impl/dnn/batch_norm.cpp](src/opr/impl/dnn/batch_norm.cpp)
- [src/opr/include/megbrain/opr/dnn/batch_norm.h](src/opr/include/megbrain/opr/dnn/batch_norm.h)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This document describes the build system used by MegEngine, which is responsible for compiling the framework's source code and generating libraries and Python packages. The build system is primarily based on CMake with additional scripts for packaging and platform-specific configurations. This page covers the overall architecture, key components, and typical build workflows.

For information about specific pre-built packages, see [Python Wheel Building](#8.2). For a guide on setting up a development environment for building the framework, see [Build Configuration](#8.1).

## Build System Architecture

The MegEngine build system consists of several interconnected components that handle different aspects of the build process.

```mermaid
graph TD
    subgraph "Build Tools"
        CMake["CMake (Core build system)"]
        Ninja["Ninja (Build executor)"]
        Scripts["Shell scripts"]
    end

    subgraph "Build Configuration"
        CMakeRoot["CMakeLists.txt\n(Root configuration)"]
        CMakeModules["cmake/\n(Modules)"]
        ModuleConfig["Component-specific\nCMakeLists.txt"]
    end

    subgraph "Build Targets"
        LibTargets["Library targets\n(megengine_shared, lite_shared)"]
        PythonTargets["Python targets\n(_imperative_rt, wheel packages)"]
        TestTargets["Test targets\n(megbrain_test, megdnn_test)"]
    end

    CMake --> CMakeRoot
    CMakeRoot --> CMakeModules
    CMakeRoot --> ModuleConfig
    ModuleConfig --> LibTargets
    ModuleConfig --> PythonTargets
    ModuleConfig --> TestTargets
    CMake --> Ninja
    Ninja --> LibTargets
    Ninja --> PythonTargets
    Ninja --> TestTargets
    Scripts --> CMake
```

Sources: [CMakeLists.txt:1-901](), [src/CMakeLists.txt:1-307](), [dnn/src/CMakeLists.txt:1-323](), [imperative/CMakeLists.txt:1-148]()

The build system is organized hierarchically:

1. **Root CMakeLists.txt**: Defines global build options, detects architecture, configures compiler flags, and includes other CMake modules
2. **Component-specific CMakeLists.txt**: Located in subdirectories like `src/`, `dnn/src/`, and `imperative/`, these files define how to build specific components
3. **CMake modules**: Located in the `cmake/` directory, these files handle specific aspects like finding dependencies or configuring third-party libraries
4. **Build scripts**: Shell scripts in `scripts/cmake-build/` and `scripts/whl/` that simplify the build process for different use cases

## Build Configuration Options

MegEngine's build system provides numerous configuration options to customize the build. Here are the most important ones:

| Option | Description | Default |
|--------|-------------|---------|
| `MGE_WITH_CUDA` | Enable CUDA support | ON |
| `MGE_WITH_CUDNN_SHARED` | Use shared CUDNN instead of static | ON |
| `MGE_WITH_LITE` | Build with lite inference library | ON |
| `MGE_WITH_TRT` | Build with TensorRT support | ON |
| `MGE_WITH_DISTRIBUTED` | Build with distributed training support | ON |
| `MGE_BUILD_IMPERATIVE_RT` | Build Python module | ON |
| `MGE_INFERENCE_ONLY` | Build for inference only (no training) | OFF |
| `MGE_ENABLE_RTTI` | Build with runtime type information | ON |
| `MGE_ENABLE_EXCEPTIONS` | Build with exception support | ON |
| `MGE_ENABLE_LOGGING` | Build with logging support | ON |
| `MGE_WITH_TEST` | Enable tests | OFF |
| `BUILD_SHARED_LIBS` | Build shared libraries instead of static | ON |
| `MGE_ARCH` | Target architecture | AUTO |

These options can be set via command line arguments to CMake or through helper build scripts.

Sources: [CMakeLists.txt:63-101](), [src/megbrain_build_config.h.in:1-267]()

## Build Process Flow

The build process typically follows these steps:

```mermaid
flowchart TD
    subgraph "Configuration Phase"
        UserInput["User invokes build script\n(e.g., host_build.sh)"]
        CMakeConfig["CMake configuration\n(CMakeCache.txt generation)"]
        ThirdPartyPrep["Third-party dependency preparation"]
    end
    
    subgraph "Build Phase"
        Compilation["Source compilation\n(object files)"]
        Linking["Library linking\n(shared/static libraries)"]
        ModuleBuilding["Python module building"]
    end
    
    subgraph "Packaging Phase"
        PostBuild["Post-build operations\n(strip, copy)"]
        WheelBuilding["Python wheel building\n(if requested)"]
        Installation["Installation\n(if requested)"]
    end
    
    UserInput --> ThirdPartyPrep
    ThirdPartyPrep --> CMakeConfig
    CMakeConfig --> Compilation
    Compilation --> Linking
    Linking --> ModuleBuilding
    ModuleBuilding --> PostBuild
    PostBuild --> WheelBuilding
    PostBuild --> Installation
```

Sources: [scripts/cmake-build/BUILD_README.md:19-173](), [scripts/whl/BUILD_PYTHON_WHL_README.md:36-103]()

## Key Components

The build system generates several key components:

1. **Core Libraries**:
   - `megbrain`: Core functionality (object library)
   - `megdnn`: Deep neural network operators (object library)
   - `megengine_shared`: Main shared library combining core components

2. **Python Bindings**:
   - `_imperative_rt`: Python extension module

3. **Lite Libraries**:
   - `lite_static`: Static library for inference
   - `lite_shared`: Shared library for inference
   - `lite_shared_whl`: Version for Python wheel packaging

4. **Test Executables**:
   - `megbrain_test`: Tests for core functionality
   - `megdnn_test`: Tests for neural network operators
   - `imperative_test`: Tests for Python bindings

Sources: [src/CMakeLists.txt:109-307](), [dnn/src/CMakeLists.txt:47-323](), [imperative/CMakeLists.txt:35-148](), [lite/CMakeLists.txt:46-371]()

## Python Wheel Building

MegEngine provides specialized scripts for building Python wheels for various platforms:

```mermaid
flowchart TD
    subgraph "Platform Selection"
        BuildWheelScript["Scripts/whl/*_build_whl.sh"]
        Linux["Linux\n(manylinux2014)"]
        Windows["Windows"]
        MacOS["macOS"]
    end
    
    subgraph "SDK Configuration"
        CUDA["CUDA configuration\n(cu101, cu111, cu118)"]
        CPUOnly["CPU-only"]
        AccelLibs["Other accelerator libs\n(Cambricon, Atlas)"]
    end
    
    subgraph "Multi-Python Support"
        PythonVersions["Python versions\n(3.6-3.10)"]
        CMakeSetup["Configure CMake for\ncurrent Python version"]
        BuildLibs["Build libraries and module"]
        Packaging["Package as wheel"]
    end
    
    BuildWheelScript --> Linux
    BuildWheelScript --> Windows
    BuildWheelScript --> MacOS
    
    Linux --> CUDA
    Linux --> CPUOnly
    Linux --> AccelLibs
    Windows --> CUDA
    Windows --> CPUOnly
    MacOS --> CPUOnly
    
    CUDA --> PythonVersions
    CPUOnly --> PythonVersions
    AccelLibs --> PythonVersions
    
    PythonVersions --> CMakeSetup
    CMakeSetup --> BuildLibs
    BuildLibs --> Packaging
```

The wheel building process involves:

1. Setting up the build environment (Docker for Linux)
2. Configuring the SDK version (CPU-only or specific CUDA version)
3. Building for multiple Python versions sequentially
4. For each Python version:
   - Configuring CMake with the correct Python paths
   - Running the build
   - Copying required dependencies
   - Creating the wheel package

Sources: [scripts/whl/manylinux2014/build_wheel_common.sh:1-503](), [scripts/whl/windows/windows_build_whl.sh:1-590](), [scripts/whl/macos/macos_build_whl.sh:1-266](), [imperative/python/setup.py:1-154]()

## Platform-Specific Considerations

### Linux

- Uses Docker with manylinux2014 for compatible wheel packages
- Supports multiple CUDA versions and CPU-only builds
- Special handling for different Python versions

### Windows

- Requires MSVC with Clang/LLVM toolchain
- Special handling for Windows XP compatibility
- Library path configurations for CUDA and other dependencies

### macOS

- CPU-only builds
- Special handling for universal2 (arm64/x86_64) builds
- Configuration for minimum deployment target

### Cross-compilation

- Support for ARM Android, ARM Linux, RISCV Linux
- iOS support on macOS hosts
- Toolchain file selection

Sources: [CMakeLists.txt:107-245](), [CMakeLists.txt:290-339](), [scripts/cmake-build/BUILD_README.md:92-125]()

## Helper Build Scripts

MegEngine provides several helper scripts to simplify the build process:

1. **host_build.sh**: Builds MegEngine for the host platform
2. **cross_build_android_arm_inference.sh**: Cross-compiles for Android ARM
3. **cross_build_linux_arm_inference.sh**: Cross-compiles for Linux ARM
4. **cross_build_linux_riscv_inference.sh**: Cross-compiles for RISC-V
5. **cross_build_ios_arm_inference.sh**: Cross-compiles for iOS
6. **build_wheel_common.sh**: Builds Python wheels for various platforms

These scripts accept arguments to customize the build configuration.

Sources: [scripts/cmake-build/BUILD_README.md:129-172](), [scripts/whl/BUILD_PYTHON_WHL_README.md:38-103]()

## Typical Build Workflows

### Development Build

For development and debugging:

```bash
# CPU-only build with debug symbols
./scripts/cmake-build/host_build.sh -d

# CUDA-enabled build with debug symbols
./scripts/cmake-build/host_build.sh -c -d

# Build with Python support
./scripts/cmake-build/host_build.sh -t
```

### Release Build

For optimized release builds:

```bash
# CPU-only release build
./scripts/cmake-build/host_build.sh

# CUDA-enabled release build
./scripts/cmake-build/host_build.sh -c

# Inference-only optimized build
EXTRA_CMAKE_ARGS="-DMGE_INFERENCE_ONLY=ON" ./scripts/cmake-build/host_build.sh
```

### Python Wheel Build

For building distributable Python packages:

```bash
# CPU-only wheel
./scripts/whl/manylinux2014/build_wheel_common.sh -sdk cpu

# CUDA 11.8 wheel
./scripts/whl/manylinux2014/build_wheel_common.sh -sdk cu118

# Build for specific Python versions
ALL_PYTHON="38 39" ./scripts/whl/manylinux2014/build_wheel_common.sh -sdk cpu
```

Sources: [scripts/whl/BUILD_PYTHON_WHL_README.md:42-103](), [scripts/cmake-build/BUILD_README.md:131-172]()

## Internal Build System Structure

The overall structure of MegEngine's build components:

```mermaid
graph TD
    subgraph "Core Components"
        Megbrain["megbrain (Core library)"]
        Megdnn["megdnn (Neural network operators)"]
        Megengine["megengine (Main library)"]
        ImperativeRT["_imperative_rt (Python module)"]
    end
    
    subgraph "Lite Components"
        LiteStatic["lite_static (Static library)"]
        LiteShared["lite_shared (Shared library)"]
        LiteWhl["lite_shared_whl (For wheel)"]
    end
    
    subgraph "Executables"
        LoadAndRun["load_and_run (Inference tool)"]
        Tests["Test executables"]
    end
    
    subgraph "Packages"
        PythonWhl["Python wheel package"]
    end
    
    Megbrain --> Megengine
    Megdnn --> Megengine
    Megengine --> ImperativeRT
    Megengine --> LiteStatic
    
    LiteStatic --> LiteShared
    LiteStatic --> LiteWhl
    
    Megengine --> LoadAndRun
    LiteStatic --> LoadAndRun
    
    Megbrain --> Tests
    Megdnn --> Tests
    
    ImperativeRT --> PythonWhl
    LiteWhl --> PythonWhl
```

Sources: [src/CMakeLists.txt:109-307](), [dnn/src/CMakeLists.txt:9-323](), [imperative/CMakeLists.txt:35-148](), [lite/CMakeLists.txt:46-371]()

This diagram illustrates how different components are combined to create the final libraries, executables, and packages.

## Conclusion

MegEngine's build system provides a flexible, cross-platform framework for building the library with various configurations and options. It accommodates different use cases, from development and debugging to creating optimized releases and distributable packages. The CMake-based system, supplemented by helper scripts, simplifies the complex process of building for different platforms and with different feature sets.

---

# Page: CMake Build Configuration

# CMake Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/gflags.cmake](cmake/gflags.cmake)
- [dnn/src/CMakeLists.txt](dnn/src/CMakeLists.txt)
- [dnn/test/CMakeLists.txt](dnn/test/CMakeLists.txt)
- [imperative/CMakeLists.txt](imperative/CMakeLists.txt)
- [imperative/test/CMakeLists.txt](imperative/test/CMakeLists.txt)
- [lite/CMakeLists.txt](lite/CMakeLists.txt)
- [lite/example/c_example/CMakeLists.txt](lite/example/c_example/CMakeLists.txt)
- [lite/example/cpp_example/CMakeLists.txt](lite/example/cpp_example/CMakeLists.txt)
- [lite/load_and_run/CMakeLists.txt](lite/load_and_run/CMakeLists.txt)
- [lite/test/CMakeLists.txt](lite/test/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/megbrain_build_config.h.in](src/megbrain_build_config.h.in)
- [src/opr/impl/dnn/batch_norm.cpp](src/opr/impl/dnn/batch_norm.cpp)
- [src/opr/include/megbrain/opr/dnn/batch_norm.h](src/opr/include/megbrain/opr/dnn/batch_norm.h)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This document outlines the CMake build system used by MegEngine, explaining how it configures, compiles, and manages dependencies for the framework. It provides a comprehensive guide to the build options, architecture support, platform-specific configurations, and primary build targets.

## Overview

MegEngine uses CMake as its primary build system to create both static and shared libraries, Python extensions, and various utility executables. The build system supports multiple platforms (Linux, Windows, macOS, Android, iOS) and architectures (x86_64, ARM, etc.) while managing dependencies like CUDA, cuDNN, and various other libraries.

```mermaid
flowchart TD
    subgraph "Build System Components"
        CMakeConfig["Root CMakeLists.txt\nMain configuration"]
        SrcCMake["src/CMakeLists.txt\nCore libraries"]
        DNNCMake["dnn/src/CMakeLists.txt\nMegDNN library"]
        ImperativeCMake["imperative/CMakeLists.txt\nPython bindings"]
        LiteCMake["lite/CMakeLists.txt\nLite version"]
        TestCMake["test/CMakeLists.txt\nTest executables"]
    end
    
    CMakeConfig --> SrcCMake
    CMakeConfig --> DNNCMake
    CMakeConfig --> ImperativeCMake
    CMakeConfig --> LiteCMake
    CMakeConfig --> TestCMake
    
    subgraph "Output Targets"
        MegBrain["megbrain\nCore tensor and graph library"]
        MegDNN["megdnn\nDeep learning operators"]
        MegEngine["megengine\nMain library"]
        ImperativeRT["_imperative_rt\nPython extension"]
        LiteLib["lite_static/lite_shared\nLightweight inference"]
        TestExecs["Test executables"]
    end
    
    SrcCMake --> MegBrain
    SrcCMake --> MegEngine
    DNNCMake --> MegDNN
    ImperativeCMake --> ImperativeRT
    LiteCMake --> LiteLib
    TestCMake --> TestExecs
```

Sources: [CMakeLists.txt:1-1178](), [src/CMakeLists.txt:1-307](), [dnn/src/CMakeLists.txt:1-323](), [imperative/CMakeLists.txt:1-148](), [lite/CMakeLists.txt:1-237](), [test/CMakeLists.txt:1-71]()

## Build Options

MegEngine provides numerous build options to customize the build process. These options can be configured using `-D` flags when running CMake.

### Core Build Options

The following table summarizes the main build options:

| Option | Default | Description |
|--------|---------|-------------|
| `MGE_WITH_CUDA` | `ON` | Enable CUDA support |
| `MGE_WITH_JIT` | `ON` | Enable Just-In-Time compilation |
| `MGE_WITH_JIT_MLIR` | `OFF` | Enable MLIR JIT backend |
| `MGE_WITH_HALIDE` | `OFF` | Enable Halide JIT |
| `MGE_WITH_DISTRIBUTED` | `ON` | Enable distributed training |
| `MGE_INFERENCE_ONLY` | `OFF` | Build for inference only (no training) |
| `MGE_WITH_TEST` | `OFF` | Build test executables |
| `MGE_BUILD_IMPERATIVE_RT` | `ON` | Build Python extension module |
| `BUILD_SHARED_LIBS` | `ON` | Build shared libraries (vs static) |
| `MGE_ARCH` | `AUTO` | Target architecture (x86_64, armv7, aarch64, etc.) |
| `MGE_ENABLE_RTTI` | `ON` | Enable RTTI (Run-Time Type Information) |
| `MGE_ENABLE_EXCEPTIONS` | `ON` | Enable exception handling |
| `MGE_ENABLE_LOGGING` | `ON` | Enable logging functionality |

These options can be set when configuring the build:

```bash
cmake -DMGE_WITH_CUDA=OFF -DMGE_INFERENCE_ONLY=ON <source_dir>
```

Sources: [CMakeLists.txt:63-101]()

### Platform-Specific Options

There are additional options specific to certain platforms:

| Option | Platform | Description |
|--------|----------|-------------|
| `MGE_STATIC_LINK_WITH_VC_RUNTIME` | Windows | Static link with Visual C++ runtime |
| `MGE_DEPLOY_INFERENCE_ON_WINDOWS_XP` | Windows | Enable deployment on Windows XP |
| `MGE_ARMV8_2_FEATURE_FP16` | ARM | Enable ARMv8.2-A+fp16 support |
| `MGE_WITH_ROCM` | AMD | Enable ROCm support |
| `MGE_WITH_ATLAS` | Atlas | Enable Atlas acceleration |

Sources: [CMakeLists.txt:71-141](), [CMakeLists.txt:623-665]()

## Architecture Support

MegEngine supports multiple CPU architectures, either automatically detected or manually specified using the `MGE_ARCH` option.

```mermaid
flowchart LR
    ArchConfig["MGE_ARCH Setting"]
    
    ArchConfig -->|"AUTO (default)"| AutoDetect["Architecture Auto-Detection"]
    ArchConfig -->|"x86_64"| X86_64["x86_64 Build"]
    ArchConfig -->|"i386"| I386["i386 Build"]
    ArchConfig -->|"armv7"| ARMV7["ARM v7 Build"]
    ArchConfig -->|"aarch64"| AARCH64["ARM v8 (64-bit) Build"]
    ArchConfig -->|"naive"| Naive["Naive Build\n(minimal platform-specific code)"]
    ArchConfig -->|"fallback"| Fallback["Fallback Build"]
    
    AutoDetect -->|"Based on CMAKE_SYSTEM_PROCESSOR"| DetectedArch["Detected Architecture"]
    
    subgraph "CPU-Specific Optimizations"
        X86Opt["x86 Optimizations\n- AVX/AVX2/FMA\n- MKL/OpenBLAS"]
        ARMOpt["ARM Optimizations\n- NEON\n- ARM Compute Library"]
    end
    
    X86_64 --> X86Opt
    I386 --> X86Opt
    ARMV7 --> ARMOpt
    AARCH64 --> ARMOpt
```

Sources: [CMakeLists.txt:36-48](), [CMakeLists.txt:341-356](), [dnn/src/CMakeLists.txt:11-37]()

### Cross-Compilation Support

The build system detects cross-compilation and automatically configures the appropriate architecture:

- Android: Sets `MGE_ARCH` based on `ANDROID_ARCH_NAME`
- iOS: Sets `MGE_ARCH` based on `IOS_ARCH`
- OHOS (Harmony OS): Sets `MGE_ARCH` based on `OHOS_ARCH`
- Other: May use `ARM_CROSS_BUILD_ARCH` environment variable

Sources: [CMakeLists.txt:290-339]()

## Build Targets and Components

MegEngine is composed of several main components, each with its own build targets:

```mermaid
flowchart TD
    subgraph "Core Libraries"
        MegBrain["megbrain\nCore implementation"]
        MegDNN["megdnn\nDNN operators"]
        MegEngine["megengine\nStatic library"]
        MegEngineShared["megengine_shared\nShared library"]
    end
    
    subgraph "Python Module"
        ImperativeRT["_imperative_rt\nPython extension"]
    end
    
    subgraph "Lite Version"
        LiteStatic["lite_static\nStatic library"]
        LiteShared["lite_shared\nShared library"]
        LiteStaticAllInOne["lite_static_all_in_one\nAll dependencies included"]
        LoadAndRun["load_and_run\nModel loading utility"]
    end
    
    subgraph "Testing"
        MegBrainTest["megbrain_test\nCore tests"]
        MegDNNTest["megdnn_test\nOperator tests"]
        ImperativeTest["imperative_test\nPython API tests"]
        LiteTest["lite_test\nLite version tests"]
    end
    
    MegDNN --> MegEngine
    MegBrain --> MegEngine
    MegBrain --> MegEngineShared
    MegDNN --> MegEngineShared
    
    MegEngineShared --> ImperativeRT
    
    MegBrain -.-> LiteStatic
    LiteStatic --> LiteShared
    LiteStatic --> LiteStaticAllInOne
    LiteStatic --> LoadAndRun
    
    MegEngine -.-> MegBrainTest
    MegDNN -.-> MegDNNTest
    ImperativeRT -.-> ImperativeTest
    LoadAndRun -.-> LiteTest
```

Sources: [src/CMakeLists.txt:1-307](), [dnn/src/CMakeLists.txt:231-322](), [imperative/CMakeLists.txt:35-73](), [lite/CMakeLists.txt:46-146](), [test/CMakeLists.txt:26-70](), [lite/load_and_run/CMakeLists.txt:6-97]()

### Main Libraries

- **megbrain**: Core implementation containing tensor system, operators, and graph optimization
- **megdnn**: Deep learning operators implementation with hardware-specific optimizations
- **megengine**: Main static library
- **megengine_shared**: Main shared library

### Python Integration

The `_imperative_rt` target builds the Python extension module that provides the interface between Python and the C++ core.

Sources: [imperative/CMakeLists.txt:35-90]()

### Lite Version

Lightweight versions for inference:

- **lite_static**: Static library for minimal inference
- **lite_shared**: Shared library version
- **lite_static_all_in_one**: Single static library with all dependencies included

Sources: [lite/CMakeLists.txt:46-146]()

## Dependency Management

MegEngine manages various dependencies that can be enabled or disabled based on build options.

### Mandatory Dependencies

- **flatbuffers**: Used for serialization
- **gflags**: Command-line flag parsing

Sources: [CMakeLists.txt:751-768](), [cmake/gflags.cmake:1-4]()

### Optional Dependencies

- **CUDA and related libraries**:
  - CUDA toolkit
  - cuDNN
  - TensorRT
  - CUPTI

- **Deep learning accelerators**:
  - MKL-DNN
  - ROCm
  - Cambricon
  - Atlas

- **Distributed training**:
  - protobuf
  - ZeroMQ

Sources: [CMakeLists.txt:616-891](), [CMakeLists.txt:753-774]()

## Development Build Configuration

Here's a typical workflow for configuring and building MegEngine for development:

1. **Basic configuration**:
   ```bash
   mkdir build && cd build
   cmake -DCMAKE_BUILD_TYPE=RelWithDebInfo ..
   ```

2. **Configure for development with tests**:
   ```bash
   cmake -DCMAKE_BUILD_TYPE=Debug -DMGE_WITH_TEST=ON ..
   ```

3. **Configure for minimal inference build**:
   ```bash
   cmake -DMGE_INFERENCE_ONLY=ON -DMGE_WITH_MINIMUM_SIZE=ON ..
   ```

4. **Building**:
   ```bash
   cmake --build . -j$(nproc)
   ```

Sources: [CMakeLists.txt:357-361]()

## Cross-Platform Considerations

### Windows-Specific Configuration

The build system has specific handling for Windows:

- Uses clang-cl as the compiler
- Configures static/dynamic linking of MSVC runtime
- Disables certain features that are not yet supported on Windows

Sources: [CMakeLists.txt:106-211](), [CMakeLists.txt:374-520]()

### Android Configuration

- Detects Android toolchain
- Sets appropriate architecture
- Links against required Android libraries (like log)

Sources: [CMakeLists.txt:298-309](), [src/CMakeLists.txt:251-255]()

### iOS Configuration

- Sets build to static libraries
- Disables cpuinfo and dotprod optimizations
- Configures appropriate architecture based on IOS_ARCH

Sources: [CMakeLists.txt:273-276](), [CMakeLists.txt:317-330](), [src/megbrain_build_config.h.in:107-112]()

## Build Configuration Generation

The build system generates configuration headers that control feature availability:

```mermaid
flowchart TD
    CMakeOptions["CMake Options\nSet at configure time"]
    BuildConfigHeader["megbrain_build_config.h\nFeature configuration"]
    LiteBuildConfigHeader["lite_build_config.h\nLite version configuration"]
    
    CMakeOptions --> BuildConfigHeader
    CMakeOptions --> LiteBuildConfigHeader
    
    subgraph "Source Code"
        CoreCode["MegEngine Core\nChecks configuration macros"]
        DNNCode["MegDNN\nUses configuration macros"]
        LiteCode["MegEngine Lite\nUses lite configuration"]
    end
    
    BuildConfigHeader --> CoreCode
    BuildConfigHeader --> DNNCode
    LiteBuildConfigHeader --> LiteCode
```

Sources: [src/megbrain_build_config.h.in:1-267](), [lite/CMakeLists.txt:36-37]()

The primary configuration header (`megbrain_build_config.h`) defines various macros that control:

- Hardware backends (CUDA, ROCm, Cambricon, etc.)
- Feature availability (logging, exceptions, RTTI)
- Optimization flags
- Platform-specific features

Sources: [src/megbrain_build_config.h.in:1-267]()

## Conclusion

MegEngine's CMake build system provides a flexible and comprehensive configuration mechanism that supports various platforms, architectures, and use cases. By understanding and properly configuring the build options, developers can customize MegEngine for specific deployment scenarios, from high-performance training environments to resource-constrained inference deployments.

---

# Page: Python Wheel Building

# Python Wheel Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [cmake/cpp_redis.cmake](cmake/cpp_redis.cmake)
- [imperative/python/megengine/tools/mge](imperative/python/megengine/tools/mge)
- [imperative/python/requires-test.txt](imperative/python/requires-test.txt)
- [imperative/python/setup.py](imperative/python/setup.py)
- [imperative/python/test/run.sh](imperative/python/test/run.sh)
- [imperative/python/test/unit/utils/test_utils.py](imperative/python/test/unit/utils/test_utils.py)
- [imperative/src/impl/utils/base64.cpp](imperative/src/impl/utils/base64.cpp)
- [imperative/src/include/megbrain/imperative/utils/base64.h](imperative/src/include/megbrain/imperative/utils/base64.h)
- [scripts/cmake-build/BUILD_README.md](scripts/cmake-build/BUILD_README.md)
- [scripts/whl/BUILD_PYTHON_WHL_README.md](scripts/whl/BUILD_PYTHON_WHL_README.md)
- [scripts/whl/macos/macos_build_whl.sh](scripts/whl/macos/macos_build_whl.sh)
- [scripts/whl/macos/macos_whl_env_prepare.sh](scripts/whl/macos/macos_whl_env_prepare.sh)
- [scripts/whl/manylinux2014/Dockerfile](scripts/whl/manylinux2014/Dockerfile)
- [scripts/whl/manylinux2014/Dockerfile_aarch64](scripts/whl/manylinux2014/Dockerfile_aarch64)
- [scripts/whl/manylinux2014/Dockerfile_aarch64_ubuntu2004](scripts/whl/manylinux2014/Dockerfile_aarch64_ubuntu2004)
- [scripts/whl/manylinux2014/build_image.sh](scripts/whl/manylinux2014/build_image.sh)
- [scripts/whl/manylinux2014/build_wheel_common.sh](scripts/whl/manylinux2014/build_wheel_common.sh)
- [scripts/whl/manylinux2014/do_build_common.sh](scripts/whl/manylinux2014/do_build_common.sh)
- [scripts/whl/manylinux2014/init_image.sh](scripts/whl/manylinux2014/init_image.sh)
- [scripts/whl/manylinux2014/init_ubuntu2004.sh](scripts/whl/manylinux2014/init_ubuntu2004.sh)
- [scripts/whl/utils/utils.sh](scripts/whl/utils/utils.sh)
- [scripts/whl/windows/windows_build_whl.sh](scripts/whl/windows/windows_build_whl.sh)

</details>



This page documents the process of building Python wheels for MegEngine. It covers the steps required to build wheels for various platforms (Linux, Windows, macOS, and Android), with different Python versions and support for different hardware acceleration backends like CUDA.

For information on the overall build system, see [CMake Build Configuration](#8.1).

## Overview of Wheel Building in MegEngine

MegEngine provides a set of scripts for building Python wheels across multiple platforms with support for different Python versions and hardware configurations. The wheel building process packages the C++ core of MegEngine along with Python bindings into distributable packages.

```mermaid
flowchart TD
    Start["Start Build Process"] --> PrepThirdParty["Prepare Third-Party Dependencies"]
    PrepThirdParty --> ConfigBuild["Configure Build Parameters"]
    ConfigBuild --> LoopPyVer["Loop Through Python Versions"]
    LoopPyVer --> BuildCore["Build C++ Core Libraries"]
    BuildCore --> BuildBindings["Build Python Bindings"]
    BuildBindings --> PackageWheel["Package Python Wheel"]
    PackageWheel --> OutputWhl["Output .whl Files"]
    
    subgraph "Configuration Parameters"
        ConfigBuild --> SDK["SDK Configuration (CPU/CUDA/etc.)"]
        ConfigBuild --> PythonVer["Python Version"]
        ConfigBuild --> BuildFlags["Build Flags"]
    end
    
    subgraph "Build Steps"
        BuildCore --> CMake["Run CMake"]
        BuildCore --> Ninja["Run Ninja Build"]
        BuildBindings --> CheckBindings["Verify Python Bindings"]
    end
    
    subgraph "Packaging Steps"
        PackageWheel --> CopyLibs["Copy Shared Libraries"]
        PackageWheel --> PatchPaths["Patch Library Paths"]
        PackageWheel --> SetupPy["Run setup.py bdist_wheel"]
    end
```

Sources:
- [scripts/whl/manylinux2014/build_wheel_common.sh]()
- [scripts/whl/manylinux2014/do_build_common.sh]()
- [scripts/whl/macos/macos_build_whl.sh]()
- [scripts/whl/windows/windows_build_whl.sh]()

## Supported Platforms and Python Versions

MegEngine's wheel building system supports the following platforms:

| Platform | Supported Python Versions | Build Script |
|----------|---------------------------|-------------|
| Linux | 3.6, 3.7, 3.8, 3.9, 3.10 | `scripts/whl/manylinux2014/build_wheel_common.sh` |
| macOS | 3.6, 3.7, 3.8, 3.9, 3.10 (x86_64)<br>3.8, 3.9, 3.10 (arm64) | `scripts/whl/macos/macos_build_whl.sh` |
| Windows | 3.6, 3.7, 3.8, 3.9, 3.10 | `scripts/whl/windows/windows_build_whl.sh` |
| Android | 3.6, 3.7, 3.8, 3.9, 3.10 | `scripts/whl/android/android_build_whl.sh` |

Each platform's wheel building process accommodates specific requirements, including:
- Linux: Uses manylinux2014 standard for broad compatibility across Linux distributions
- macOS: Builds for both Intel (x86_64) and Apple Silicon (arm64) architectures
- Windows: Handles Windows-specific library dependencies and path requirements
- Android: Builds through the Termux environment

Sources:
- [scripts/whl/BUILD_PYTHON_WHL_README.md:1-4]()
- [scripts/whl/macos/macos_build_whl.sh:46-53]()
- [scripts/whl/manylinux2014/do_build_common.sh:145-156]()

## Wheel Structure and Components

```mermaid
flowchart TD
    Wheel["Python Wheel Package (.whl)"] --> CorePkg["megengine Package"]
    Wheel --> LitePkg["megenginelite Package"]
    
    subgraph "Core Package Components"
        CorePkg --> PythonAPI["Python API Modules"]
        CorePkg --> CoreModule["core Module"]
        
        PythonAPI --> Functional["functional Module"]
        PythonAPI --> Module["module Module"]
        PythonAPI --> AutoDiff["autodiff Module"]
        
        CoreModule --> ImperativeRT["_imperative_rt.so/pyd"]
        CoreModule --> LibDir["lib Directory"]
        
        LibDir --> MegEngineLib["libmegengine_shared.so/dll"]
        LibDir --> DependLibs["External Libraries"]
    end
    
    subgraph "Lite Package Components"
        LitePkg --> LiteLibs["libs Directory"]
        LiteLibs --> LiteSharedLib["liblite_shared_whl.so/pyd"]
    end
    
    subgraph "External Dependencies"
        DependLibs --> CUDALibs["CUDA Libraries"]
        DependLibs --> CUDNNLibs["cuDNN Libraries"]
        DependLibs --> TRTLibs["TensorRT Libraries"]
        DependLibs --> CambriconLibs["Cambricon Libraries"]
        DependLibs --> AscendLibs["Ascend Libraries"]
    end
```

Sources:
- [imperative/python/setup.py:63-82]()
- [scripts/whl/manylinux2014/do_build_common.sh:87-102]()
- [scripts/whl/manylinux2014/do_build_common.sh:125-140]()

## Build Process for Different Platforms

### Linux (manylinux2014)

The Linux wheel building process uses Docker to ensure compatibility with the manylinux2014 standard:

1. The process starts with `build_wheel_common.sh` which configures the build environment
2. A Docker container is launched with the appropriate environment
3. Inside the container, `do_build_common.sh` executes the build process
4. The script builds wheels for each specified Python version
5. Libraries are copied and their paths are patched using `patchelf`
6. Final wheels are placed in the output directory

```mermaid
flowchart TD
    Start["Start Linux Build"] --> Config["Configure Build Environment"]
    Config --> DockerRun["Run Docker Container"]
    DockerRun --> BuildLoop["Loop Through Python Versions"]
    BuildLoop --> BuildCore["Build Core Libraries"]
    BuildCore --> PatchLibs["Patch Library Paths"]
    PatchLibs --> Package["Package Wheel"]
    Package --> Output["Output Wheel to wheelhouse/"]
    
    subgraph "SDK Configuration"
        Config --> CPUOnly["CPU Only"]
        Config --> CUDAVersions["CUDA Versions (10.1, 11.1, etc.)"]
        Config --> Cambricon["Cambricon Support"]
        Config --> Ascend["Ascend Support"]
    end
    
    subgraph "Build Environment"
        DockerRun --> ManyLinux["manylinux2014 Docker Image"]
        DockerRun --> MountVolumes["Mount Code & Dependencies"]
    end
    
    subgraph "Shared Library Handling"
        PatchLibs --> CopyExternalLibs["Copy External Libraries"]
        PatchLibs --> SetRpath["Set RPATH with patchelf"]
        PatchLibs --> StripSymbols["Strip Debug Symbols"]
    end
```

Example command:
```
./scripts/whl/manylinux2014/build_wheel_common.sh -sdk cu118
```

Sources:
- [scripts/whl/manylinux2014/build_wheel_common.sh:417-502]()
- [scripts/whl/manylinux2014/do_build_common.sh:209-325]()

### macOS

The macOS wheel building process handles both x86_64 and arm64 architectures:

1. Configures the Python environment using pyenv
2. Builds for each specified Python version
3. Handles libraries for macOS using `install_name_tool`
4. Sets the correct deployment target for compatibility
5. On arm64, builds universal2 wheels

```mermaid
flowchart TD
    Start["Start macOS Build"] --> ThirdParty["Prepare Third-Party Code"]
    ThirdParty --> BuildLoop["Loop Through Python Versions"]
    BuildLoop --> ConfigPython["Configure Python Environment"]
    ConfigPython --> BuildLibs["Build Libraries"]
    BuildLibs --> CopyLibs["Copy Libraries"]
    CopyLibs --> FixPaths["Fix Library Paths"]
    FixPaths --> Package["Package Wheel"]
    Package --> RenameWheel["Rename for Target Platform"]
    
    subgraph "Environment Setup"
        ConfigPython --> PyEnv["Configure pyenv Python"]
        ConfigPython --> SetPythonPaths["Set Python Library & Include Paths"]
    end
    
    subgraph "Platform Specifics"
        BuildLibs --> SetOSXTarget["Set OSX Deployment Target (10.15)"]
        FixPaths --> InstallNameTool["Use install_name_tool"]
    end
    
    subgraph "Architecture Handling"
        RenameWheel --> IntelWheel["x86_64: macosx_10_14_x86_64.whl"]
        RenameWheel --> AppleSilicon["arm64: macosx_10_14_universal2.whl"]
    end
```

Example command:
```
./scripts/whl/macos/macos_build_whl.sh
```

Sources:
- [scripts/whl/macos/macos_build_whl.sh:112-248]()
- [scripts/whl/macos/macos_build_whl.sh:229-238]()

### Windows

The Windows wheel building process handles Windows-specific requirements:

1. Configures the build environment for Windows
2. Sets up SDK dependencies (CUDA, cuDNN, TensorRT) if building with GPU support
3. Builds for each specified Python version
4. Handles Windows-specific DLL dependencies
5. Packages into platform-specific wheels

```mermaid
flowchart TD
    Start["Start Windows Build"] --> ThirdParty["Prepare Third-Party Code"]
    ThirdParty --> BuildLoop["Loop Through Python Versions"]
    BuildLoop --> ConfigPython["Configure Python Environment"]
    ConfigPython --> BuildLibs["Build Libraries"]
    BuildLibs --> CopyDLLs["Copy DLLs"]
    CopyDLLs --> Package["Package Wheel"]
    
    subgraph "SDK Configuration"
        Start --> SetSDK["Set SDK (cpu/cu101/cu118)"]
        SetSDK --> SetPaths["Set CUDA/cuDNN/TRT Paths"]
    end
    
    subgraph "Build Configuration"
        ConfigPython --> SetPythonPaths["Set Python Library & Include Paths"]
        BuildLibs --> SetCMakeFlags["Set CMake Flags"]
    end
    
    subgraph "Library Management"
        CopyDLLs --> CoreDLL["Copy megengine_shared.dll"]
        CopyDLLs --> CUDADLLs["Copy CUDA DLLs"]
        CopyDLLs --> CUDNNDLLs["Copy cuDNN DLLs"]
        CopyDLLs --> TRTDLLs["Copy TensorRT DLLs"]
    end
```

Example command:
```
./scripts/whl/windows/windows_build_whl.sh -sdk cu118
```

Sources:
- [scripts/whl/windows/windows_build_whl.sh:252-356]()
- [scripts/whl/windows/windows_build_whl.sh:208-224]()

## Hardware Acceleration Support

MegEngine supports building wheels with various hardware acceleration options:

### CUDA Support

MegEngine supports multiple CUDA versions with corresponding cuDNN and TensorRT versions:

| SDK Name | CUDA Version | cuDNN Version | TensorRT Version | Supported Architectures |
|----------|--------------|---------------|------------------|-------------------------|
| cu101    | 10.1         | 7.6.3         | 6.0.1.5          | x86_64                  |
| cu111    | 11.1         | 8.0.4/8.0.5   | 7.2.1.6/7.2.2.3  | x86_64, aarch64        |
| cu112    | 11.2         | 8.0.4         | 7.2.2.3          | x86_64                  |
| cu114    | 11.4         | 8.2.1         | 7.2.2.3          | x86_64                  |
| cu118    | 11.8         | 8.6.0         | 8.5.3.1          | x86_64, aarch64        |

When building with CUDA support, the build scripts:
1. Check CUDA/cuDNN/TensorRT versions match requirements
2. Copy necessary libraries into the wheel
3. Patch library paths for runtime loading
4. Configure appropriate compilation flags for supported GPU architectures

Example for building with CUDA 11.8:
```
./scripts/whl/manylinux2014/build_wheel_common.sh -sdk cu118
```

Sources:
- [scripts/whl/manylinux2014/build_wheel_common.sh:72-311]()
- [scripts/whl/utils/utils.sh:175-288]()

### Other Hardware Acceleration

MegEngine also supports other hardware acceleration options:

1. **Cambricon** (Chinese AI chip)
   - Available through `-sdk neuware113` or `-sdk neuware115`
   - Copies necessary Cambricon libraries into the wheel

2. **Ascend** (Huawei AI chip)
   - Available through `-sdk cann_8_0_RC1_alpha003`
   - Copies necessary Ascend libraries into the wheel

3. **CPU Only**
   - Available through `-sdk cpu`
   - Builds without hardware acceleration support

Sources:
- [scripts/whl/manylinux2014/build_wheel_common.sh:313-401]()

## Customization Options

The wheel building process supports various customization options:

### Python Version Selection

You can specify which Python versions to build for using the `ALL_PYTHON` environment variable:

```bash
# Linux (build only for Python 3.8)
ALL_PYTHON="38" ./scripts/whl/manylinux2014/build_wheel_common.sh -sdk cpu

# macOS (build only for Python 3.9)
ALL_PYTHON="3.9.4" ./scripts/whl/macos/macos_build_whl.sh

# Windows (build only for Python 3.10)
ALL_PYTHON="3.10.1" ./scripts/whl/windows/windows_build_whl.sh -sdk cpu
```

Sources:
- [scripts/whl/BUILD_PYTHON_WHL_README.md:46-49]()
- [scripts/whl/BUILD_PYTHON_WHL_README.md:61-64]()
- [scripts/whl/BUILD_PYTHON_WHL_README.md:72-75]()

### Library Bundling Options

For CUDA builds, you can choose whether to include CUDA libraries in the wheel or depend on external CUDA wheel packages:

```bash
# Build with CUDA libraries included in the wheel
./scripts/whl/manylinux2014/build_wheel_common.sh -sdk cu118 -l

# Build depending on external CUDA wheel packages (default)
./scripts/whl/manylinux2014/build_wheel_common.sh -sdk cu118
```

When building without the `-l` flag, the wheel will have dependencies on packages like `nvidia-cuda-runtime-cu11`, which users will need to install separately.

Sources:
- [scripts/whl/manylinux2014/build_wheel_common.sh:20-40]()
- [imperative/python/setup.py:84-94]()

## Version Naming and Packaging

The wheel version naming follows Python's PEP 440 specification:

```
[Package Name]-[Version Number][+Local Version]-[Python Tag]-[ABI Tag]-[Platform Tag].whl
```

For MegEngine, the version number is defined in `megengine/version.py`, and additional information is added based on:

1. `PUBLIC_VERSION_POSTFIX` - For release candidates or development versions
2. `SDK_NAME` - Indicates hardware support (e.g., "cpu", "cu118")
3. `LOCAL_VERSION` - Any additional local version information

Example versions:
- `MegEngine-1.12.0+cu118-cp38-cp38-manylinux2014_x86_64.whl` - CUDA 11.8 build for Python 3.8
- `MegEngine-1.12.0+cpu-cp39-cp39-macosx_10_14_x86_64.whl` - CPU-only build for Python 3.9 on macOS

Sources:
- [imperative/python/setup.py:34-61]()
- [scripts/whl/manylinux2014/do_build_common.sh:300-317]()
- [scripts/whl/macos/macos_build_whl.sh:229-238]()

## Development and Testing

For Python development and testing without creating a wheel, you can:

1. Build just the Python bindings using `host_build.sh -t` flag
2. Set the PYTHONPATH environment variable to use the development build
3. Run tests using the provided test scripts

Example for development:
```bash
# Build with Python bindings (debug mode, CPU)
scripts/cmake-build/host_build.sh -d -t

# Run Python with path to development files
PYTHONPATH=imperative/python:$PYTHONPATH python3
```

Example for testing:
```bash
# Test CPU build
imperative/python/test/run.sh cpu

# Test CUDA build
imperative/python/test/run.sh cuda
```

Sources:
- [scripts/whl/BUILD_PYTHON_WHL_README.md:92-102]()
- [imperative/python/test/run.sh:1-51]()

## Troubleshooting Common Issues

### Python Version Compatibility

If you encounter errors related to Python version mismatch, ensure:
1. The Python version is supported (see the supported versions table)
2. The build environment has the correct Python development files
3. For Linux builds, you're using the correct manylinux Docker image

Common error: `can not find valid rt file`

Sources:
- [scripts/whl/manylinux2014/do_build_common.sh:173-202]()
- [scripts/whl/macos/macos_build_whl.sh:77-98]()

### CUDA/cuDNN/TensorRT Version Mismatch

If you encounter errors related to CUDA version mismatch:
1. Check that your installed CUDA/cuDNN/TensorRT versions match the required versions
2. Ensure the correct paths are set in environment variables
3. For specific version requirements, see the "CUDA Support" section

Common error: `please check the Environment must use CUDA NO.[VERSION]`

Sources:
- [scripts/whl/utils/utils.sh:269-287]()

### Library Path Issues

If the built wheel fails to load at runtime due to library path issues:
1. For Linux, ensure `patchelf` has correctly set the RPATH
2. For macOS, ensure `install_name_tool` has correctly set the library paths
3. For Windows, ensure all required DLLs are in the correct location

Common error: `ImportError: cannot open shared object file`

Sources:
- [scripts/whl/manylinux2014/do_build_common.sh:93-116]()
- [scripts/whl/macos/macos_build_whl.sh:207-225]()

---

# Page: Developer Tools

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dnn/include/megdnn/oprs/cv.h](dnn/include/megdnn/oprs/cv.h)
- [imperative/python/megengine/core/tensor/dtype.py](imperative/python/megengine/core/tensor/dtype.py)
- [imperative/python/megengine/module/__init__.py](imperative/python/megengine/module/__init__.py)
- [imperative/python/megengine/module/vision.py](imperative/python/megengine/module/vision.py)
- [imperative/python/megengine/tools/network_visualize.py](imperative/python/megengine/tools/network_visualize.py)
- [imperative/python/megengine/utils/module_stats.py](imperative/python/megengine/utils/module_stats.py)
- [imperative/python/megengine/utils/module_utils.py](imperative/python/megengine/utils/module_utils.py)
- [imperative/python/megengine/utils/network.py](imperative/python/megengine/utils/network.py)
- [imperative/python/megengine/utils/network_node.py](imperative/python/megengine/utils/network_node.py)
- [imperative/python/test/unit/optimizer/test_lamb.py](imperative/python/test/unit/optimizer/test_lamb.py)
- [imperative/python/test/unit/utils/test_module_stats.py](imperative/python/test/unit/utils/test_module_stats.py)
- [imperative/python/test/unit/utils/test_network.py](imperative/python/test/unit/utils/test_network.py)
- [imperative/src/impl/ops/specializations.cpp](imperative/src/impl/ops/specializations.cpp)
- [imperative/src/impl/ops/vision.cpp](imperative/src/impl/ops/vision.cpp)
- [imperative/tablegen/generated/enum_macro.h](imperative/tablegen/generated/enum_macro.h)
- [imperative/tablegen/generated/hash.txt](imperative/tablegen/generated/hash.txt)
- [imperative/tablegen/generated/opdef.cpp.inl](imperative/tablegen/generated/opdef.cpp.inl)
- [imperative/tablegen/generated/opdef.cpy.inl](imperative/tablegen/generated/opdef.cpy.inl)
- [imperative/tablegen/generated/opdef.h.inl](imperative/tablegen/generated/opdef.h.inl)
- [imperative/tablegen/generated/opdef.py.inl](imperative/tablegen/generated/opdef.py.inl)
- [scripts/whl/android/utils.sh](scripts/whl/android/utils.sh)
- [src/core/include/megbrain/ir/ops.td](src/core/include/megbrain/ir/ops.td)
- [src/custom/impl/platform/custom_cuda.cpp](src/custom/impl/platform/custom_cuda.cpp)
- [src/custom/include/megbrain/custom/platform/custom_cuda.h](src/custom/include/megbrain/custom/platform/custom_cuda.h)
- [src/opr/impl/customop/cropandpad/opr_impl.cpp](src/opr/impl/customop/cropandpad/opr_impl.cpp)
- [src/opr/impl/customop/cropandpad/opr_impl.h](src/opr/impl/customop/cropandpad/opr_impl.h)

</details>



This document covers the developer tools provided by MegEngine for analyzing, visualizing, and manipulating neural network models. These tools are primarily aimed at developers working with MegEngine models to understand model complexity, memory usage, computational cost, and internal structure.

For information about operator definitions, see [Operator Definition System](#9.1). For network analysis tools, see [Network Analysis and Visualization](#9.2).

## Overview of Developer Tools

MegEngine provides several developer tools to help with model development, debugging, and optimization:

1. **Module Statistics** - Tools for analyzing model parameters, computational complexity (FLOPs), and memory usage
2. **Network Visualization** - Tools for visualizing model architecture and exporting to TensorBoard
3. **Network Management** - Utilities for loading, manipulating, and saving model graphs
4. **Vision Module Utilities** - Specialized tools for computer vision models

```mermaid
graph TD
    subgraph "Developer Tools"
        ModStats["Module Statistics\nimperative/python/megengine/utils/module_stats.py"]
        NetVis["Network Visualization\nimperative/python/megengine/tools/network_visualize.py"]
        NetMgmt["Network Management\nimperative/python/megengine/utils/network.py"]
        ModuleUtils["Module Utilities\nimperative/python/megengine/utils/module_utils.py"]
    end
    
    subgraph "Core Components"
        TensorSystem["Tensor System"]
        ModuleSystem["Module System\nimperative/python/megengine/module"]
        ImperativeRT["Imperative Runtime"]
    end
    
    ModStats --> ModuleSystem
    ModStats --> TensorSystem
    NetVis --> NetMgmt
    NetMgmt --> ImperativeRT
    ModuleUtils --> ModuleSystem
```

Sources:
- [imperative/python/megengine/utils/module_stats.py]()
- [imperative/python/megengine/tools/network_visualize.py]()
- [imperative/python/megengine/utils/network.py]()
- [imperative/python/megengine/utils/module_utils.py]()
- [imperative/python/megengine/module/__init__.py]()

## Module Statistics

The module statistics tools enable developers to analyze and profile neural network models, including:
- Parameter counting and memory usage
- Computational complexity (FLOPs)
- Activation memory requirements
- Receptive field analysis

### Main Interface

The primary entry point for statistics gathering is the `module_stats()` function:

```python
def module_stats(
    model: M.Module,
    inputs: Iterable[np.ndarray] = None,
    input_shapes: list = None,
    cal_params: bool = True,
    cal_flops: bool = True,
    cal_activations: bool = True,
    logging_to_stdout: bool = True,
    bar_length_max: int = 20,
)
```

### Architecture

```mermaid
flowchart TD
    subgraph "Module Stats Main Function"
        moduleStats["module_stats()"]
    end
    
    subgraph "Core Statistics Functions"
        getOpStats["get_op_stats()\nCalculate operation statistics"]
        getParamStats["get_param_stats()\nCalculate parameter statistics"]
        getActivationStats["get_activation_stats()\nCalculate activation memory"]
    end
    
    subgraph "Summary Functions"
        sumOpStats["sum_op_stats()"]
        sumParamStats["sum_param_stats()"]
        sumActivationStats["sum_activations_stats()"]
    end
    
    subgraph "Reporting Functions"
        printOpStats["print_op_stats()"]
        printParamStats["print_param_stats()"] 
        printActivationStats["print_activations_stats()"]
        printSummary["print_summary()"]
    end
    
    subgraph "Registration System"
        registerFlops["register_flops()"]
        registerReceptiveField["register_receptive_field()"]
        hookModules["hook_modules"]
    end
    
    moduleStats --> getOpStats
    moduleStats --> getParamStats
    moduleStats --> getActivationStats
    
    getOpStats --> sumOpStats
    getParamStats --> sumParamStats
    getActivationStats --> sumActivationStats
    
    sumOpStats --> printOpStats
    sumParamStats --> printParamStats
    sumActivationStats --> printActivationStats
    
    sumOpStats --> printSummary
    sumParamStats --> printSummary
    sumActivationStats --> printSummary
    
    registerFlops --> getOpStats
    registerReceptiveField --> getOpStats
    hookModules --> moduleStats
```

Sources:
- [imperative/python/megengine/utils/module_stats.py:424-633]()

### Registration System

MegEngine provides a registration system to calculate FLOPs and receptive fields for custom module types:

```python
# Register FLOPs calculation for custom modules
@register_flops(MyCustomModule)
def flops_my_module(module, inputs, outputs):
    # Calculate and return FLOPs
    return flops_count

# Register receptive field calculation for custom modules
@register_receptive_field(MyCustomModule)
def receptive_field_my_module(module, inputs, outputs):
    # Calculate and return receptive field and stride
    return (rf_h, rf_w), (stride_h, stride_w)
```

Sources:
- [imperative/python/megengine/utils/module_stats.py:69-86]()
- [imperative/python/megengine/utils/network_node.py:364-421]()

### Example Output

The module statistics tools generate tables with detailed information about each layer's parameters, computational cost, and memory usage:

```
flops stats: 
name          class_name    input_shapes                  output_shapes                flops       flops_cum   percentage  bar
conv1         Conv2d        [(1, 3, 224, 224)]            [(1, 64, 112, 112)]         118.01 MOPs 118.01 MOPs 1.41%      #
bn1           BatchNorm2d   [(1, 64, 112, 112)]           [(1, 64, 112, 112)]         5.12 MOPs   123.13 MOPs 0.06%      
...
total                                                      8.37 G                      8.37 GOPs                           

param stats:
name          dtype         shape                mean         std          param_dim   nbits size        size_cum    percentage  size_bar
conv1.weight  float32       (64, 3, 7, 7)        -0.000145    0.0351       9408        32    37.63 KiB   37.63 KiB   0.15%      
bn1.weight    float32       (64,)                0.999        0.00316      64          32    256 B       37.89 KiB   0.00%      
...
total                                                                      25.56 M             102.24 MiB

summary 
item                         value
#params                      60
total_param_dims             25.56 M
total_param_size             102.24 MiB
total_flops                  8.37 GOPs
total_act_dims               16.81 M
total_act_size               67.23 MiB
flops/param_size             85.806
```

Sources:
- [imperative/python/megengine/utils/module_stats.py:175-421]()

## Network Visualization and Analysis

MegEngine provides tools for visualizing and analyzing network structures, including TensorBoard integration.

### Network Visualization

The `visualize()` function is the main entry point for network visualization:

```python
def visualize(
    model_path: str,
    log_path: str,
    input: np.ndarray = None,
    inp_dict: dict = None,
    cal_params: bool = True,
    cal_flops: bool = True,
    cal_activations: bool = True,
    logging_to_stdout: bool = True,
    bar_length_max: int = 20,
)
```

This function:
1. Loads a serialized MegEngine model
2. Analyzes its structure
3. Calculates statistics such as FLOPs and parameter count
4. Generates visualization data for TensorBoard

```mermaid
flowchart TD
    subgraph "Network Visualization Process"
        visualize["visualize()"]
        loadNetwork["Network.load()"]
        resetBatchSize["reset_batch_size()"]
        graphCompile["_compile()"]
        
        calculateStats["Calculate Statistics"]
        getFlops["get_op_stats()"]
        getParams["get_param_stats()"]
        getActivation["get_activation_stats()"]
        
        generateTensorboard["Generate TensorBoard"]
        graphDef["GraphDef"]
        runMetadata["RunMetadata"]
        
        printStats["Print Statistics"]
    end
    
    visualize --> loadNetwork
    loadNetwork --> resetBatchSize
    resetBatchSize --> graphCompile
    
    graphCompile --> calculateStats
    calculateStats --> getFlops
    calculateStats --> getParams
    calculateStats --> getActivation
    
    calculateStats --> generateTensorboard
    generateTensorboard --> graphDef
    generateTensorboard --> runMetadata
    
    calculateStats --> printStats
```

Sources:
- [imperative/python/megengine/tools/network_visualize.py:32-276]()

### Network Management

The `Network` class provides tools for loading, manipulating, and saving network graphs:

```python
# Load a model
graph = Network.load(model_path)

# Replace variables in the graph
graph.replace_vars({old_var: new_var})

# Replace operators in the graph
graph.replace_oprs({old_opr: new_opr})

# Save the modified model
graph.dump(output_file)
```

Key features:
- Loading and saving models
- Adding and removing outputs
- Replacing variables and operators
- Optimizing for inference

```mermaid
flowchart TD
    subgraph "Network Class Core Components"
        Network["Network Class"]
        
        subgraph "Loading & Saving"
            load["load()"]
            dump["dump()"]
        end
        
        subgraph "Graph Manipulation"
            replaceVars["replace_vars()"]
            replaceOprs["replace_oprs()"]
            addOutput["add_output()"]
            removeOutput["remove_output()"]
        end
        
        subgraph "Network Data"
            inputVars["input_vars"]
            outputVars["output_vars"]
            allOprs["all_oprs"]
            allVars["all_vars"]
        end
        
        subgraph "Query & Filter"
            oprFilter["opr_filter"]
            varFilter["var_filter"]
            paramsFilter["params_filter"]
        end
    end
    
    Network --> load
    Network --> dump
    
    Network --> replaceVars
    Network --> replaceOprs
    Network --> addOutput
    Network --> removeOutput
    
    Network --> inputVars
    Network --> outputVars
    Network --> allOprs
    Network --> allVars
    
    Network --> oprFilter
    Network --> varFilter
    Network --> paramsFilter
```

Sources:
- [imperative/python/megengine/utils/network.py:29-542]()

## Network Node System

MegEngine's network analysis is built on a system of `VarNode` and `OpNode` classes that represent variables and operators in a computation graph.

### VarNode

`VarNode` represents a variable in the computation graph. It inherits from `Tensor` and adds functionality for network analysis:

```python
class VarNode(NetworkNode, Tensor):
    # Properties
    @property
    def users(self): ...  # List of operators using this variable
    
    @property
    def owner(self): ...  # Operator that produced this variable
    
    @property
    def shape(self): ...  # Shape with symbolic or inferred dimensions
```

### OpNode

`OpNode` represents an operator in the computation graph:

```python
class OpNode(NetworkNode):
    # Fields
    inputs = []  # Input variables
    outputs = []  # Output variables
    params = {}  # Operator parameters
    
    # Methods
    def compile(self): ...  # Compile the operator
    def add_inp_var(self, x): ...  # Add input variable
    def add_out_var(self, x): ...  # Add output variable
```

Specialized OpNode classes include:
- `Elemwise` - Element-wise operations
- `TypeCvt` - Type conversion
- `MatrixMul` - Matrix multiplication
- `ConvolutionForward` - Convolution operations

```mermaid
classDiagram
    class NetworkNode {
        <<abstract>>
    }
    
    class VarNode {
        -_users
        -_owner
        -_name
        -_id
        +var()
        +owner()
        +users()
        +shape()
    }
    
    class OpNode {
        +inputs
        +outputs
        +params
        +compile()
        +add_inp_var()
        +add_out_var()
    }
    
    class ConstOpBase {
        +set_value()
        +numpy()
        +device
    }
    
    class ImmutableTensor {
    }
    
    class Host2DeviceCopy {
    }
    
    class ReadOnlyOpNode {
    }
    
    class SpecializedOpNodes {
        Elemwise
        TypeCvt
        MatrixMul
        ConvolutionForward
        ...
    }
    
    NetworkNode <|-- VarNode
    NetworkNode <|-- OpNode
    OpNode <|-- ConstOpBase
    OpNode <|-- Host2DeviceCopy
    OpNode <|-- ReadOnlyOpNode
    OpNode <|-- SpecializedOpNodes
    ConstOpBase <|-- ImmutableTensor
```

Sources:
- [imperative/python/megengine/utils/network_node.py:22-678]()

## Vision Module Utilities

MegEngine provides specialized modules for computer vision tasks, with utilities for:

- Image augmentation and transformation
- Noise addition
- Spatial transformations
- Blur and sharpening effects

Key modules include:
- `AdditiveGaussianNoise` - Add Gaussian noise to images
- `LinearContrast` - Adjust image contrast
- `Rotate` - Rotate images
- `GaussianBlur` - Apply Gaussian blur to images
- `Emboss` - Add emboss effect to images

```mermaid
flowchart TD
    subgraph "Vision Module Base Classes"
        Module["Module\n(Base class)"]
        AdditiveElemwise["AdditiveElemwise\nBase class for noise modules"]
        ActiveBlur["ActiveBlur\nBase class for blur effects"]
    end
    
    subgraph "Noise Addition"
        AdditiveGaussianNoise["AdditiveGaussianNoise"]
        AdditivePoissionNoise["AdditivePoissonNoise"]
        AdditiveLaplaceNoise["AdditiveLaplaceNoise"]
    end
    
    subgraph "Image Effects"
        LinearContrast["LinearContrast"]
        Emboss["Emboss"]
        Sharpen["Sharpen"]
    end
    
    subgraph "Spatial Transformations"
        Resize["Resize"]
        Rotate["Rotate"]
        Flip["Flip"]
    end
    
    Module --> AdditiveElemwise
    Module --> ActiveBlur
    Module --> LinearContrast
    
    AdditiveElemwise --> AdditiveGaussianNoise
    AdditiveElemwise --> AdditivePoissionNoise
    AdditiveElemwise --> AdditiveLaplaceNoise
    
    ActiveBlur --> Emboss
    ActiveBlur --> Sharpen
```

Sources:
- [imperative/python/megengine/module/vision.py:33-443]()

## Conclusion

MegEngine's developer tools provide a comprehensive suite of utilities for analyzing, visualizing, and manipulating neural network models. These tools can help developers understand model complexity, optimize performance, and debug issues in their models.

The core components include:
- Module statistics for analyzing model complexity
- Network visualization and TensorBoard integration
- Network manipulation utilities for modifying model graphs
- Vision module utilities for computer vision tasks

Together, these tools form a powerful development environment for MegEngine users.

Sources:
- [imperative/python/megengine/utils/module_stats.py]()
- [imperative/python/megengine/tools/network_visualize.py]()
- [imperative/python/megengine/utils/network.py]()
- [imperative/python/megengine/utils/network_node.py]()
- [imperative/python/megengine/module/vision.py]()

---

# Page: Operator Definition System

# Operator Definition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dnn/include/megdnn/oprs/cv.h](dnn/include/megdnn/oprs/cv.h)
- [imperative/python/megengine/module/__init__.py](imperative/python/megengine/module/__init__.py)
- [imperative/python/megengine/module/vision.py](imperative/python/megengine/module/vision.py)
- [imperative/python/test/unit/optimizer/test_lamb.py](imperative/python/test/unit/optimizer/test_lamb.py)
- [imperative/src/impl/ops/specializations.cpp](imperative/src/impl/ops/specializations.cpp)
- [imperative/src/impl/ops/vision.cpp](imperative/src/impl/ops/vision.cpp)
- [imperative/tablegen/generated/enum_macro.h](imperative/tablegen/generated/enum_macro.h)
- [imperative/tablegen/generated/hash.txt](imperative/tablegen/generated/hash.txt)
- [imperative/tablegen/generated/opdef.cpp.inl](imperative/tablegen/generated/opdef.cpp.inl)
- [imperative/tablegen/generated/opdef.cpy.inl](imperative/tablegen/generated/opdef.cpy.inl)
- [imperative/tablegen/generated/opdef.h.inl](imperative/tablegen/generated/opdef.h.inl)
- [imperative/tablegen/generated/opdef.py.inl](imperative/tablegen/generated/opdef.py.inl)
- [src/core/include/megbrain/ir/ops.td](src/core/include/megbrain/ir/ops.td)
- [src/custom/impl/platform/custom_cuda.cpp](src/custom/impl/platform/custom_cuda.cpp)
- [src/custom/include/megbrain/custom/platform/custom_cuda.h](src/custom/include/megbrain/custom/platform/custom_cuda.h)
- [src/opr/impl/customop/cropandpad/opr_impl.cpp](src/opr/impl/customop/cropandpad/opr_impl.cpp)
- [src/opr/impl/customop/cropandpad/opr_impl.h](src/opr/impl/customop/cropandpad/opr_impl.h)

</details>



The Operator Definition System in MegEngine provides a framework for defining, registering, and implementing neural network operators. This system establishes a clean separation between operator definitions (inputs, outputs, parameters) and their implementations, enabling maintainable and extensible code.

For information about using operators in your models, see [Functional API](#2.1) and [Module API](#2.3).

## Overview of the System

The Operator Definition System consists of several key components:

1. **TableGen Definitions**: High-level operator specifications in `.td` files
2. **OpDef Base Class**: Common functionality and interface for all operators
3. **Code Generation**: Automated generation of C++ and Python boilerplate code
4. **Operator Registration**: Mechanism to associate operator definitions with implementations
5. **Implementation Functions**: Actual behavior implementation for each operator

Together, these components enable the framework to support a wide range of operators while maintaining consistency across implementations.

## Architecture and Flow

The following diagram illustrates the flow from operator definition to usage:

```mermaid
graph TD
    subgraph "Definition Phase"
        TD["TableGen Definition<br>(src/core/include/megbrain/ir/ops.td)"] --> TG["TableGen Compiler"]
        TG --> CG["Generated Code"]
        CG --> CH["C++ Headers<br>(opdef.h.inl)"]
        CG --> CI["C++ Implementation<br>(opdef.cpp.inl)"]
        CG --> PB["Python Bindings<br>(opdef.py.inl, opdef.cpy.inl)"]
    end

    subgraph "Implementation Phase"
        OI["Operator Implementation<br>(specializations.cpp)"] --> OR["OP_TRAIT_REG<br>Registration"]
        CH --> OR
    end

    subgraph "Usage Phase"
        OR --> CU["C++ Usage"]
        PB --> PU["Python Module API"]
    end
```

Sources: [src/core/include/megbrain/ir/ops.td](), [imperative/src/impl/ops/specializations.cpp](), [imperative/tablegen/generated/opdef.h.inl](), [imperative/tablegen/generated/opdef.cpp.inl](), [imperative/tablegen/generated/opdef.py.inl](), [imperative/tablegen/generated/opdef.cpy.inl]()

## TableGen Definitions

Operators are defined in TableGen (`.td`) files using a specialized syntax that concisely describes their properties.

### Example Operator Definitions

From `src/core/include/megbrain/ir/ops.td`, here are some example definitions:

```
def Elemwise : MgbHashableOp<"Elemwise", [ElemwiseParam], [NoSideEffect]> {
  let inputs = (ins Variadic<AnyType>:$input);
  let results = (outs AnyType);
  let nameFunction = [{
    return to_string($_self.mode);
  }];
}

def MatrixMul: MgbHashableOp<"MatrixMul", [MatrixMulParam, ExecutionPolicyParamBase<"policy">]> {
  let extraArguments = (ins
    MgbUI32Attr:$dimA,
    MgbUI32Attr:$dimB
  );
}
```

These definitions specify:
- The operator name (e.g., `Elemwise`)
- Parameters (e.g., `ElemwiseParam`)
- Input/output specifications
- Additional attributes or arguments

Sources: [src/core/include/megbrain/ir/ops.td:9-686]()

## Code Generation

The TableGen compiler processes operator definitions and generates several files:

```mermaid
graph TD
    TG["TableGen"] --> CH["C++ Headers<br>(opdef.h.inl)"]
    TG --> CI["C++ Implementation<br>(opdef.cpp.inl)"]
    TG --> PB["Python Bindings<br>(opdef.py.inl)"]
    TG --> CB["C++ Python Bindings<br>(opdef.cpy.inl)"]
    TG --> EM["Enum Macros<br>(enum_macro.h)"]
    
    CH --> CC["C++ Class Definitions"]
    CH --> ED["Enum Definitions"]
    CH --> CT["Constructors"]
    CH --> MV["Member Variables"]
    
    CI --> HI["Hash Implementation"]
    CI --> SI["Same Status Check"]
    CI --> PI["Properties Implementation"]
    CI --> NI["Name Generation"]
    
    PB --> PC["Python Class Bindings"]
    PB --> PE["Python Enum Bindings"]
    PB --> PM["Python Method Bindings"]
```

### Example Generated Code

For instance, the `AdaptivePooling` operator generates a C++ class:

```cpp
class AdaptivePooling : public OpDefImplBase<AdaptivePooling> {
    MGB_DYN_TYPE_OBJ_FINAL_DECL;

public:
    using Mode = ::megdnn::param::AdaptivePooling::Mode;
    using Format = ::megdnn::param::AdaptivePooling::Format;
    Mode mode = ::megdnn::param::AdaptivePooling::Mode::MAX;
    Format format = ::megdnn::param::AdaptivePooling::Format::NCHW;
    std::vector<int32_t> shape;
    // Constructors and other methods...
};
```

And Python bindings:

```python
py::class_<AdaptivePooling, std::shared_ptr<AdaptivePooling>, OpDef> AdaptivePoolingInst(m, "AdaptivePooling");

py::enum_<AdaptivePooling::Mode>(AdaptivePoolingInst, "Mode")
    .value("MAX", AdaptivePooling::Mode::MAX)
    .value("AVERAGE", AdaptivePooling::Mode::AVERAGE)
    // ...
```

Sources: [imperative/tablegen/generated/opdef.h.inl:1-125](), [imperative/tablegen/generated/opdef.py.inl:1-58](), [imperative/tablegen/generated/opdef.cpp.inl:1-114](), [imperative/tablegen/generated/opdef.cpy.inl:1-75]()

## Operator Registration

Operators are registered using the `OP_TRAIT_REG` macro, which connects the generated class with its implementation. The following diagram shows the components that are registered:

```mermaid
graph TD
    OTR["OP_TRAIT_REG(OpName, OpClass, ImplClass)"] --> MFN["make_from_op_node<br>(Creates OpDef from operator node)"]
    OTR --> AVN["apply_on_var_node<br>(Applies on variable node - symbolic)"]
    OTR --> APT["apply_on_physical_tensor<br>(Executes on concrete tensor data)"]
    OTR --> IOA["infer_output_attrs_fallible<br>(Determines output shape/dtype)"]
    OTR --> ILC["get_input_layout_constraint<br>(Sets tensor layout requirements)"]
    OTR --> FB["fallback<br>(Default implementation)"]
```

### Example Registration

From `imperative/src/impl/ops/specializations.cpp`:

```cpp
OP_TRAIT_REG(Dimshuffle, Dimshuffle, opr::Dimshuffle)
    .make_from_op_node(make_from_op_node)
    .apply_on_var_node(apply_on_var_node)
    .apply_on_physical_tensor(apply_on_physical_tensor)
    .infer_output_attrs_fallible(infer_output_attrs_fallible)
    .fallback();
```

Sources: [imperative/src/impl/ops/specializations.cpp:135-140](), [imperative/src/impl/ops/vision.cpp:71-76]()

## Operator Implementation

Each registered function provides a specific part of the operator's behavior. The most critical functions include:

1. **make_from_op_node**: Creates an `OpDef` object from a computation graph node
2. **apply_on_var_node**: Implements symbolic execution (used in graph building)
3. **apply_on_physical_tensor**: Implements actual computation on tensor data
4. **infer_output_attrs_fallible**: Determines output tensor shape and data type

### Example Implementation

For the `Dimshuffle` operator:

```cpp
namespace dimshuffle {
std::shared_ptr<OpDef> make_from_op_node(cg::OperatorNodeBase* node_) {
    auto* node = &node_->cast_final_safe<opr::Dimshuffle>();
    std::vector<int> pattern(node->param().pattern_len);
    for (size_t i = 0; i < node->param().pattern_len; ++i) {
        pattern[i] = node->param().pattern[i];
    }
    return Dimshuffle::make(pattern);
}

auto apply_on_var_node(const OpDef& def, const VarNodeArray& inputs) {
    auto&& ds = static_cast<const Dimshuffle&>(def);
    OperatorNodeConfig config{ds.make_name()};
    return opr::Dimshuffle::make(inputs[0], ds.pattern, 0UL, config);
}

SmallVector<TensorPtr> apply_on_physical_tensor(
        const OpDef& def, const SmallVector<TensorPtr>& inputs,
        SmallVector<LogicalTensorDesc>& output_descs, const bool& validated) {
    // Implementation details...
    return {Tensor::make(src->blob(), src->offset(), out_layout)};
}
```

Sources: [imperative/src/impl/ops/specializations.cpp:36-140]()

## Python Integration

Operators defined through this system are exposed to Python in two ways:

1. As direct operator objects in the `megengine.core._imperative_rt.ops` module
2. As high-level modules in the `megengine.module` package

### Module API Example

The `Flip` module in `megengine.module.vision` uses the underlying operator:

```python
class Flip(Module):
    def __init__(self, vertical=True, horizontal=True):
        super().__init__()
        self.vertical = vertical
        self.horizontal = horizontal

    def forward(self, inp):
        assert isinstance(inp, Tensor), "expected input is megengine.Tensor, got {}".format(type(inp))
        return flip(inp, self.vertical, self.horizontal)
```

Sources: [imperative/python/megengine/module/vision.py:727-755]()

## Data Flow in Operator Execution

The following diagram shows how data flows through the operator system during execution:

```mermaid
graph TD
    subgraph "Python User Code"
        UC["User Code"] --> FA["Functional API Call<br>(e.g., flip)"]
        UC --> MA["Module API Call<br>(e.g., Flip)"]
    end
    
    subgraph "Python/C++ Bridge"
        FA --> OO["OpDef Object Creation<br>(e.g., Flip)"]
        MA --> OO
        OO --> II["Interpreter Interface"]
    end
    
    subgraph "Execution Engine"
        II --> APT["apply_on_physical_tensor"]
        APT --> PTI["Physical Tensor Implementation"]
        PTI --> DNN["MegDNN Operator"]
    end
    
    subgraph "Backend"
        DNN --> BE["Backend Implementation<br>(CPU/CUDA)"]
    end
```

Sources: [imperative/src/impl/ops/specializations.cpp:90-133](), [imperative/src/impl/ops/vision.cpp:157-174]()

## Best Practices for Defining New Operators

When adding new operators to MegEngine:

1. **Define in TableGen**: Create a clear TableGen definition in `ops.td`
2. **Provide complete implementation**: Implement all required functions for registration
3. **Follow existing patterns**: Use similar operators as templates
4. **Use namespaces**: Place implementation in anonymous namespaces to avoid collisions
5. **Handle both symbolic and physical execution**: Implement both `apply_on_var_node` and `apply_on_physical_tensor`
6. **Add proper error checking**: Validate inputs thoroughly
7. **Include layout constraints**: Add `get_input_layout_constraint` when necessary

Sources: [imperative/src/impl/ops/specializations.cpp:177-190](), [imperative/src/impl/ops/vision.cpp:177-184]()

## Conclusion

The Operator Definition System is a fundamental part of MegEngine's architecture, enabling a clean separation between operator definitions and implementations. Through its TableGen-based code generation and registration mechanism, it provides a consistent way to define and implement operators while minimizing boilerplate code.

---

# Page: Network Analysis and Visualization

# Network Analysis and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/core/tensor/dtype.py](imperative/python/megengine/core/tensor/dtype.py)
- [imperative/python/megengine/tools/network_visualize.py](imperative/python/megengine/tools/network_visualize.py)
- [imperative/python/megengine/utils/module_stats.py](imperative/python/megengine/utils/module_stats.py)
- [imperative/python/megengine/utils/module_utils.py](imperative/python/megengine/utils/module_utils.py)
- [imperative/python/megengine/utils/network.py](imperative/python/megengine/utils/network.py)
- [imperative/python/megengine/utils/network_node.py](imperative/python/megengine/utils/network_node.py)
- [imperative/python/test/unit/utils/test_module_stats.py](imperative/python/test/unit/utils/test_module_stats.py)
- [imperative/python/test/unit/utils/test_network.py](imperative/python/test/unit/utils/test_network.py)
- [scripts/whl/android/utils.sh](scripts/whl/android/utils.sh)

</details>



This page documents MegEngine's tools for analyzing and visualizing neural network models. These tools help developers understand network architecture, measure performance characteristics, and debug complex models by providing insights into computational costs, memory usage, and network structure.

## 1. Overview

MegEngine provides two primary approaches for network analysis and visualization:

1. **Module Statistics** - Analysis of module-based networks, tracking parameters, FLOPs, and activation memory usage
2. **Network Visualization** - Visualization of computation graphs with support for TensorBoard integration

These tools operate at different levels of abstraction:

```mermaid
flowchart TD
    subgraph "Analysis Level"
        ModuleLevel["Module Level\n(Python Modules)"]
        GraphLevel["Graph Level\n(Computation Graph)"]
    end
    
    subgraph "Tools"
        ModuleStats["Module Statistics\n(module_stats.py)"]
        NetworkVis["Network Visualization\n(network_visualize.py)"]
    end
    
    ModuleLevel --> ModuleStats
    GraphLevel --> NetworkVis
    
    subgraph "Outputs"
        StatsOutput["Parameter/FLOPs/Activations\nStatistics Tables"]
        VisOutput["TensorBoard\nVisualization"]
    end
    
    ModuleStats --> StatsOutput
    NetworkVis --> VisOutput
```

Sources:
- [imperative/python/megengine/utils/module_stats.py]()
- [imperative/python/megengine/tools/network_visualize.py]()

## 2. Module Statistics System

The Module Statistics system analyzes MegEngine modules to provide detailed information about a model's computational requirements and memory usage.

### 2.1 Architecture

The module statistics system works by registering hooks to module forward passes and tracking information about inputs and outputs:

```mermaid
flowchart TB
    subgraph "Module Stats System"
        direction TB
        Hook["Hook Registration"]
        Exec["Module Execution"]
        Collect["Statistics Collection"]
        Stats["Stats Aggregation"]
        Report["Report Generation"]
    end
    
    Model["User Model\n(M.Module)"] --> Hook
    Hook --> Exec
    Exec --> Collect
    Collect --> Stats
    Stats --> Report
    
    subgraph "Supported Statistics"
        FLOPs["FLOPs Counter"]
        Params["Parameter Statistics"]
        Acts["Activation Memory"]
        RF["Receptive Field"]
    end
    
    Collect --> FLOPs
    Collect --> Params
    Collect --> Acts
    Collect --> RF
```

Sources:
- [imperative/python/megengine/utils/module_stats.py:424-633]()

### 2.2 Supported Statistics

The module statistics system collects the following information:

| Statistic | Description |
|-----------|-------------|
| Parameter Count | Number of parameters in each module |
| Parameter Size | Memory footprint of parameters |
| FLOPs | Floating-point operations for inference |
| Activation Memory | Memory required for activations |
| Receptive Field | Receptive field size (for vision models) |

Each statistic is calculated per module and then aggregated to provide both detailed and summary views.

Sources:
- [imperative/python/megengine/utils/module_stats.py:87-147]()
- [imperative/python/megengine/utils/module_stats.py:257-276]()

### 2.3 FLOPs Calculation

The system provides dedicated FLOPs calculations for different module types:

```mermaid
flowchart LR
    Module["MegEngine Module"] --> ModuleType
    
    subgraph "ModuleType"
        Conv["Convolution"]
        Linear["Linear"]
        Pool["Pooling"]
        Norm["Normalization"]
        Matmul["MatrixMul"]
    end
    
    subgraph "FLOPs Calculation"
        ConvCalc["flops_convNd()"]
        LinearCalc["flops_linear()"]
        PoolCalc["flops_pool()"]
        NormCalc["flops_norm()"]
        MatmulCalc["flops_matmul()"]
    end
    
    Conv --> ConvCalc
    Linear --> LinearCalc
    Pool --> PoolCalc
    Norm --> NormCalc
    Matmul --> MatmulCalc
    
    ConvCalc --> TotalFLOPs
    LinearCalc --> TotalFLOPs
    PoolCalc --> TotalFLOPs
    NormCalc --> TotalFLOPs
    MatmulCalc --> TotalFLOPs
    
    TotalFLOPs["Aggregated FLOPs"]
```

Sources:
- [imperative/python/megengine/utils/module_stats.py:87-146]()
- [imperative/python/megengine/utils/network_node.py:364-408]()

### 2.4 Usage Example

The primary interface for module statistics is the `module_stats()` function:

```python
from megengine.utils.module_stats import module_stats

# Run statistics calculation
total_stats, stats_details = module_stats(
    model,                    # A MegEngine Module
    inputs=input_data,        # Example input or...
    input_shapes=[1, 3, 224, 224],  # ...shape specification
    cal_params=True,          # Calculate parameter stats
    cal_flops=True,           # Calculate FLOPs
    cal_activations=True,     # Calculate activation memory
    logging_to_stdout=True    # Print detailed tables
)

# Access aggregated statistics
print(f"Total parameters: {total_stats.param_dims}")
print(f"Total FLOPs: {total_stats.flops}")
print(f"Total activation memory: {total_stats.act_size}")
```

Sources:
- [imperative/python/megengine/utils/module_stats.py:424-633]()
- [imperative/python/test/unit/utils/test_module_stats.py:24-34]()

## 3. Network Visualization System

The Network Visualization system works at the computation graph level, providing analysis and visualization tools for MegEngine's internal graph representation.

### 3.1 Architecture

The Network visualization system loads a serialized MegEngine model, analyzes its graph structure, and generates visualizations for TensorBoard:

```mermaid
flowchart TB
    ModelPath["Serialized Model Path"] --> Load
    
    subgraph "Network Visualization"
        Load["Network.load()"]
        Analyze["Analyze Graph Structure"]
        Calculate["Calculate Statistics"]
        Export["Export Visualization"]
    end
    
    Load --> Analyze
    Analyze --> Calculate
    Calculate --> Export
    
    subgraph "Optional Inputs"
        UserInput["Optional Input Data"]
    end
    
    UserInput --> Analyze
    
    Export --> TensorBoard["TensorBoard Visualization"]
```

Sources:
- [imperative/python/megengine/tools/network_visualize.py:32-276]()

### 3.2 Network Structure

The Network visualization is built on MegEngine's network representation system, which consists of `VarNode` and `OpNode` classes:

```mermaid
classDiagram
    class NetworkNode {
        <<abstract>>
    }
    
    class VarNode {
        +var: megbrain_graph.VarNode
        +name: str
        +owner: OpNode
        +users: List[OpNode]
        +shape
        +graph()
    }
    
    class OpNode {
        +inputs: List[VarNode]
        +outputs: List[VarNode]
        +params: Dict
        +type: str
        +name: str
        +compile()
    }
    
    NetworkNode <|-- VarNode
    NetworkNode <|-- OpNode
    
    VarNode "n" -- "1" OpNode : owner
    OpNode "1" -- "n" VarNode : inputs
    OpNode "1" -- "n" VarNode : outputs
```

Sources:
- [imperative/python/megengine/utils/network_node.py:22-195]()
- [imperative/python/megengine/utils/network.py:29-94]()

### 3.3 Visualization Process

The network visualization process involves:

1. Loading the computation graph from a serialized model
2. Analyzing node statistics (FLOPs, parameter sizes, etc.)
3. Creating TensorBoard visualization data
4. Exporting to TensorBoard log files

```mermaid
flowchart TD
    subgraph "Input"
        ModelPath["Model Path"]
        InputData["Optional Input Data"]
    end
    
    subgraph "Graph Loading"
        Network["Network.load()"]
        Reset["reset_batch_size()"]
        Compile["_compile()"]
    end
    
    subgraph "Analysis"
        NodeStats["Calculate Node Statistics"]
        FlopsStats["Sum FLOPs Stats"]
        ParamStats["Sum Parameter Stats"]
        ActivStats["Sum Activation Stats"]
    end
    
    subgraph "TensorBoard Export"
        GraphDef["Create GraphDef"]
        NodeDef["Create NodeDef for each operation"]
        RunMetadata["Create RunMetadata"]
        Writer["TensorBoard Writer"]
    end
    
    ModelPath --> Network
    Network --> Reset
    Reset --> Compile
    InputData --> NodeStats
    
    Compile --> NodeStats
    NodeStats --> FlopsStats
    NodeStats --> ParamStats
    NodeStats --> ActivStats
    
    FlopsStats --> GraphDef
    ParamStats --> GraphDef
    ActivStats --> GraphDef
    
    GraphDef --> NodeDef
    NodeDef --> RunMetadata
    RunMetadata --> Writer
```

Sources:
- [imperative/python/megengine/tools/network_visualize.py:69-276]()

### 3.4 Usage Example

The primary interface for network visualization is the `visualize()` function:

```python
from megengine.tools.network_visualize import visualize

# Visualize a dumped MegEngine model
total_stats, stats_details = visualize(
    model_path="path/to/model.mge",  # Path to serialized model
    log_path="./log",                # TensorBoard log directory
    input=example_input,             # Optional input data
    cal_params=True,                 # Calculate parameter stats
    cal_flops=True,                  # Calculate FLOPs
    cal_activations=True,            # Calculate activation memory
    logging_to_stdout=True           # Print detailed tables
)
```

Sources:
- [imperative/python/megengine/tools/network_visualize.py:32-276]()
- [imperative/python/megengine/tools/network_visualize.py:279-345]()

## 4. Network Management and Manipulation

Beyond analysis and visualization, the Network system also provides tools for manipulating computation graphs:

### 4.1 Network Operations

The Network class supports various graph manipulation operations:

| Operation | Description |
|-----------|-------------|
| `replace_vars()` | Replace variables in the graph |
| `replace_oprs()` | Replace operators in the graph |
| `make_const()` | Add a constant tensor to the graph |
| `make_input_node()` | Add an input node to the graph |
| `add_output()` | Add output nodes to the graph |
| `remove_output()` | Remove output nodes from the graph |
| `reset_batch_size()` | Change the batch size dimension |
| `optimize_for_inference()` | Apply inference optimization passes |

Sources:
- [imperative/python/megengine/utils/network.py:165-252]()
- [imperative/python/megengine/utils/network.py:270-307]()
- [imperative/python/megengine/utils/network.py:350-377]()

### 4.2 Node Filtering

The system provides a powerful node filtering mechanism to query and manipulate specific parts of the network:

```mermaid
flowchart TD
    Network["Network"] --> NodeFilter
    
    subgraph "NodeFilter"
        Type["type()"]
        NotType["not_type()"]
        Name["name()"]
        HasInput["has_input()"]
    end
    
    subgraph "Special Filters"
        Params["params_filter"]
        DataProviders["data_providers_filter"]
        OprFilter["opr_filter"]
        VarFilter["var_filter"]
    end
    
    NodeFilter --> Type
    NodeFilter --> NotType
    NodeFilter --> Name
    NodeFilter --> HasInput
    
    Network --> Params
    Network --> DataProviders
    Network --> OprFilter
    Network --> VarFilter
```

Sources:
- [imperative/python/megengine/utils/network.py:602-834]()

## 5. Integration with Development Workflow

The network analysis and visualization tools integrate with the MegEngine development workflow to support model optimization and debugging:

```mermaid
flowchart LR
    subgraph "Development Cycle"
        direction TB
        Design["Model Design"]
        Train["Model Training"]
        Analyze["Model Analysis"]
        Optimize["Model Optimization"]
        Deploy["Model Deployment"]
    end
    
    Design --> Train
    Train --> Analyze
    Analyze --> Optimize
    Optimize --> Train
    Optimize --> Deploy
    
    subgraph "Analysis Tools"
        ModuleStats["Module Statistics"]
        NetworkVis["Network Visualization"]
        ProfilerTool["Profiler"]
    end
    
    Analyze --> ModuleStats
    Analyze --> NetworkVis
    Analyze --> ProfilerTool
    
    subgraph "Optimization Techniques"
        ReduceParams["Reduce Parameters"]
        ReduceFLOPs["Reduce FLOPs"]
        OptimizeMemory["Optimize Memory Usage"]
    end
    
    ModuleStats --> ReduceParams
    ModuleStats --> ReduceFLOPs
    ModuleStats --> OptimizeMemory
    NetworkVis --> ReduceFLOPs
    NetworkVis --> OptimizeMemory
```

Sources:
- [imperative/python/megengine/utils/module_stats.py:434-445]()
- [imperative/python/megengine/tools/network_visualize.py:43-59]()

## 6. Common Use Cases

### 6.1 Model Optimization

Analyze model statistics to identify potential optimization targets:

- Identify modules with high FLOPs that could be optimized
- Find parameter-heavy layers that could be pruned or quantized
- Detect memory bottlenecks in activation storage

### 6.2 Model Debugging

Use visualization to debug model structure:

- Verify model architecture matches design expectations
- Visualize data flow through the network
- Check tensor shapes throughout the model

### 6.3 Model Comparison

Compare different model architectures:

- Compare FLOPs count across model variants
- Analyze parameter efficiency between architectures
- Evaluate memory usage tradeoffs

## 7. Summary

MegEngine's network analysis and visualization tools provide comprehensive capabilities for understanding model architecture and performance characteristics. The module statistics system offers detailed insights into computational costs and memory usage, while the network visualization system provides graph-level analysis and visualization for deeper understanding of model structure.

These tools enable developers to optimize models for specific hardware targets, identify performance bottlenecks, and debug complex model architectures.