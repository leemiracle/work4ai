<!-- source: DeepWiki mcp.deepwiki.com · repo Oneflow-Inc/oneflow · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/upload_oss/action.yml](.github/actions/upload_oss/action.yml)
- [.github/actions/whl/action.yml](.github/actions/whl/action.yml)
- [.github/workflows/canary.yml](.github/workflows/canary.yml)
- [.github/workflows/community_release.yml](.github/workflows/community_release.yml)
- [.github/workflows/on_merge.yml](.github/workflows/on_merge.yml)
- [.github/workflows/priv_release.yml](.github/workflows/priv_release.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/simple.yml](.github/workflows/simple.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [ci/check/clang_tidy_warnings_as_errors_on_diff](ci/check/clang_tidy_warnings_as_errors_on_diff)
- [ci/check/lintutils.py](ci/check/lintutils.py)
- [ci/check/run_clang_format.py](ci/check/run_clang_format.py)
- [ci/check/run_clang_tidy.py](ci/check/run_clang_tidy.py)
- [ci/check/run_py_format.py](ci/check/run_py_format.py)
- [ci/manylinux/build-gcc9.sh](ci/manylinux/build-gcc9.sh)
- [ci/manylinux/build.sh](ci/manylinux/build.sh)
- [cmake/caches/ci/canary/cuda.cmake](cmake/caches/ci/canary/cuda.cmake)
- [cmake/caches/ci/cpu.cmake](cmake/caches/ci/cpu.cmake)
- [cmake/caches/ci/cuda-xla.cmake](cmake/caches/ci/cuda-xla.cmake)
- [cmake/caches/ci/cuda.cmake](cmake/caches/ci/cuda.cmake)
- [cmake/oneflow.cmake](cmake/oneflow.cmake)
- [cmake/third_party.cmake](cmake/third_party.cmake)
- [cmake/third_party/absl.cmake](cmake/third_party/absl.cmake)
- [cmake/third_party/eigen.cmake](cmake/third_party/eigen.cmake)
- [cmake/third_party/flash_attention.cmake](cmake/third_party/flash_attention.cmake)
- [cmake/third_party/glog.cmake](cmake/third_party/glog.cmake)
- [cmake/third_party/googletest.cmake](cmake/third_party/googletest.cmake)
- [cmake/third_party/grpc.cmake](cmake/third_party/grpc.cmake)
- [cmake/third_party/json.cmake](cmake/third_party/json.cmake)
- [cmake/third_party/libjpeg-turbo.cmake](cmake/third_party/libjpeg-turbo.cmake)
- [cmake/third_party/opencv.cmake](cmake/third_party/opencv.cmake)
- [cmake/third_party/protobuf.cmake](cmake/third_party/protobuf.cmake)
- [cmake/third_party/re2.cmake](cmake/third_party/re2.cmake)
- [cmake/third_party/zlib.cmake](cmake/third_party/zlib.cmake)
- [cmake/util.cmake](cmake/util.cmake)
- [docker/package/manylinux/build_wheel.py](docker/package/manylinux/build_wheel.py)
- [docs/source/environment_variables.rst](docs/source/environment_variables.rst)
- [docs/source/oneflow.rst](docs/source/oneflow.rst)
- [docs/source/tensor.rst](docs/source/tensor.rst)
- [docs/source/troubleshooting.md](docs/source/troubleshooting.md)
- [oneflow/api/python/framework/tensor_functions.cpp](oneflow/api/python/framework/tensor_functions.cpp)
- [oneflow/core/autograd/gradient_funcs/layer_norm.cpp](oneflow/core/autograd/gradient_funcs/layer_norm.cpp)
- [oneflow/core/functional/functional_api.yaml](oneflow/core/functional/functional_api.yaml)
- [oneflow/core/functional/impl/array_functor.cpp](oneflow/core/functional/impl/array_functor.cpp)
- [oneflow/core/functional/impl/math_functor.cpp](oneflow/core/functional/impl/math_functor.cpp)
- [oneflow/core/functional/impl/nn_functor.cpp](oneflow/core/functional/impl/nn_functor.cpp)
- [oneflow/core/functional/impl/nn_grad_functor.cpp](oneflow/core/functional/impl/nn_grad_functor.cpp)
- [oneflow/core/graph/exec_graph.cpp](oneflow/core/graph/exec_graph.cpp)
- [oneflow/core/graph/exec_graph.h](oneflow/core/graph/exec_graph.h)
- [oneflow/core/graph/op_graph.cpp](oneflow/core/graph/op_graph.cpp)
- [oneflow/core/graph/op_graph.h](oneflow/core/graph/op_graph.h)
- [oneflow/core/job/job.proto](oneflow/core/job/job.proto)
- [oneflow/core/job/job_conf.proto](oneflow/core/job/job_conf.proto)
- [oneflow/core/job/job_desc.cpp](oneflow/core/job/job_desc.cpp)
- [oneflow/core/job/job_desc.h](oneflow/core/job/job_desc.h)
- [oneflow/core/job/oneflow.cpp](oneflow/core/job/oneflow.cpp)
- [oneflow/core/job/runtime.cpp](oneflow/core/job/runtime.cpp)
- [oneflow/core/job_rewriter/auto_mixed_precision.cpp](oneflow/core/job_rewriter/auto_mixed_precision.cpp)
- [oneflow/core/job_rewriter/auto_mixed_precision_lists.cpp](oneflow/core/job_rewriter/auto_mixed_precision_lists.cpp)
- [oneflow/core/kernel/boxing_kernel.cpp](oneflow/core/kernel/boxing_kernel.cpp)
- [oneflow/core/kernel/kernel.cpp](oneflow/core/kernel/kernel.cpp)
- [oneflow/core/kernel/kernel.h](oneflow/core/kernel/kernel.h)
- [oneflow/core/kernel/kernel.proto](oneflow/core/kernel/kernel.proto)
- [oneflow/core/operator/op_attribute.proto](oneflow/core/operator/op_attribute.proto)
- [oneflow/core/operator/op_conf.proto](oneflow/core/operator/op_conf.proto)
- [oneflow/core/operator/operator.cpp](oneflow/core/operator/operator.cpp)
- [oneflow/core/operator/operator.h](oneflow/core/operator/operator.h)
- [oneflow/core/register/blob.cpp](oneflow/core/register/blob.cpp)
- [oneflow/core/register/blob.h](oneflow/core/register/blob.h)
- [oneflow/core/register/blob_desc.cpp](oneflow/core/register/blob_desc.cpp)
- [oneflow/core/register/blob_desc.h](oneflow/core/register/blob_desc.h)
- [oneflow/core/register/blob_desc.proto](oneflow/core/register/blob_desc.proto)
- [oneflow/core/thread/thread.cpp](oneflow/core/thread/thread.cpp)
- [oneflow/core/thread/thread.h](oneflow/core/thread/thread.h)
- [oneflow/core/thread/thread_manager.cpp](oneflow/core/thread/thread_manager.cpp)
- [oneflow/core/thread/thread_manager.h](oneflow/core/thread/thread_manager.h)
- [oneflow/ir/include/OneFlow/OneFlowUserOps.td](oneflow/ir/include/OneFlow/OneFlowUserOps.td)
- [oneflow/ir/oneflow-lite/schemas/install_flatcc.cmake](oneflow/ir/oneflow-lite/schemas/install_flatcc.cmake)
- [oneflow/user/kernels/layer_norm_cpu_kernel.cpp](oneflow/user/kernels/layer_norm_cpu_kernel.cpp)
- [oneflow/user/ops/layer_norm_op.cpp](oneflow/user/ops/layer_norm_op.cpp)
- [python/oneflow/__init__.py](python/oneflow/__init__.py)
- [python/oneflow/__main__.py](python/oneflow/__main__.py)
- [python/oneflow/framework/docstr/__init__.py](python/oneflow/framework/docstr/__init__.py)
- [python/oneflow/framework/docstr/math_ops.py](python/oneflow/framework/docstr/math_ops.py)
- [python/oneflow/framework/docstr/tensor.py](python/oneflow/framework/docstr/tensor.py)
- [python/oneflow/framework/tensor.py](python/oneflow/framework/tensor.py)
- [tools/clean_generated_api.py](tools/clean_generated_api.py)
- [tools/create_pip_index.py](tools/create_pip_index.py)
- [tools/generate_header_list.py](tools/generate_header_list.py)
- [tools/generate_pip_version.py](tools/generate_pip_version.py)
- [tools/oneflow-tblgen/CMakeLists.txt](tools/oneflow-tblgen/CMakeLists.txt)
- [tools/oneflow-tblgen/op_schema_emitter.cpp](tools/oneflow-tblgen/op_schema_emitter.cpp)

</details>



OneFlow is a deep learning framework designed to be user-friendly, scalable, and efficient. This document provides a high-level overview of the OneFlow repository architecture, core systems, and execution model. It serves as an entry point for understanding the codebase structure and design philosophy.

OneFlow offers:
- A PyTorch-like API for user-friendly model development
- N-dimensional parallel model execution with Global Tensors
- A Graph Compiler for model acceleration and deployment
- Efficient distributed training capabilities

## System Architecture

```mermaid
graph TD
    subgraph "User Interface Layer"
        PythonAPI["Python API"]
        TensorOps["Tensor Operations"]
        NNModules["Neural Network Modules"]
        StaticGraph["Static Graph"]
    end
    
    subgraph "Core Engine Layer"
        Tensors["Tensor System"]
        Operators["Operator System"]
        Kernels["Kernel System"]
        Autograd["Autograd System"]
        JobCompilation["Job Compilation"]
        RuntimeExec["Runtime Execution"]
    end
    
    subgraph "Infrastructure Layer"
        BuildSystem["Build System"]
        TestingFramework["Testing Framework"]
        EnvInit["Environment Initialization"]
        MemoryMgmt["Memory Management"]
    end
    
    PythonAPI --> Tensors
    TensorOps --> Operators
    NNModules --> Operators
    StaticGraph --> JobCompilation
    
    Tensors --> Kernels
    Operators --> Kernels
    Autograd --> Operators
    JobCompilation --> RuntimeExec
    Kernels --> RuntimeExec
    
    EnvInit --> RuntimeExec
    MemoryMgmt --> Tensors
    MemoryMgmt --> RuntimeExec
```

The OneFlow framework is organized into three primary layers:

1. **User Interface Layer**: Entry points for framework users through Python APIs, tensor operations, neural network modules, and static graph declarations.

2. **Core Engine Layer**: Internal implementation components that execute operations, including the tensor system, operator system, kernel system, autograd system, job compilation, and runtime execution.

3. **Infrastructure Layer**: Supporting systems for building, testing, and resource management.

Sources:
- [README.md:1-96]()
- [python/oneflow/__init__.py:1-346]()
- [cmake/oneflow.cmake:1-170]()
- [oneflow/core/job/oneflow.cpp:1-140]()

## Tensor System

The tensor system forms the fundamental data structure in OneFlow. It provides operations for creating, manipulating, and computing with tensors.

```mermaid
graph LR
    subgraph "Python Layer"
        PyTensor["PyTensorObject"]
        FunctionalAPI["Functional API"]
    end
    
    subgraph "C++ Implementation"
        Tensor["Tensor"]
        TensorImpl["TensorImpl"]
        
        Tensor -->|"contains"| TensorImpl
        TensorImpl -->|"LocalTensorImpl<br>GlobalTensorImpl"| TensorStorage["TensorStorage"]
    end
    
    PyTensor <-->|"wraps"| Tensor
    FunctionalAPI -->|"creates"| Tensor
```

A OneFlow `Tensor` can be either:
- **Local Tensor**: Exists on a single device
- **Global Tensor**: Distributed across multiple devices with SBP (Split, Broadcast, Partial sum) configuration

The tensor system handles:
- Tensor creation (zeros, ones, etc.)
- Type transformations (cast, convert)
- Shape manipulations (reshape, view, transpose)
- Mathematical operations (add, mul, div, etc.)
- Device placement (CPU, CUDA)
- Autograd tracking for backpropagation

Sources:
- [python/oneflow/framework/tensor.py:1-200]()
- [oneflow/core/functional/functional_api.yaml:1-100]()
- [oneflow/core/functional/impl/array_functor.cpp:1-200]()
- [python/oneflow/__init__.py:280-346]()

## Operator System

The operator system defines computational operations that can be performed on tensors. It forms the building blocks for constructing neural networks and computational graphs.

```mermaid
graph LR
    subgraph "Operator Configuration"
        OperatorConf["OperatorConf"]
        UserOpConf["UserOpConf"]
    end
    
    subgraph "Operator Implementation"
        Operator["Operator"]
        UserOp["UserOp"]
    end
    
    subgraph "Execution"
        OpGraph["OpGraph"]
        Kernel["Kernel"]
    end
    
    OperatorConf -->|"constructs"| Operator
    UserOpConf -->|"constructs"| UserOp
    Operator -->|"added to"| OpGraph
    Operator -->|"executed by"| Kernel
    UserOp -->|"added to"| OpGraph
    UserOp -->|"executed by"| Kernel
    OpGraph -->|"infers shapes,<br>types, SBP"| BlobDesc["BlobDesc"]
```

Operators in OneFlow:
- Are defined by `OperatorConf` protobuf objects
- Can be system operators or user-defined operators
- Have corresponding kernel implementations for different devices
- Infer shapes, data types, and SBP signatures for tensors

The core files for the operator system include:
- `oneflow/core/operator/op_conf.proto`: Defines operator configuration
- `oneflow/core/operator/operator.h/cpp`: Base operator implementation
- `oneflow/core/kernel/kernel.h/cpp`: Kernel interface and base implementation

Sources:
- [oneflow/core/operator/op_conf.proto:1-400]()
- [oneflow/core/operator/operator.h:1-200]()
- [oneflow/core/operator/operator.cpp:1-200]()
- [oneflow/core/kernel/kernel.h:1-100]()
- [oneflow/core/kernel/kernel.cpp:1-50]()

## Job System (Compilation and Execution)

The Job system transforms user-defined operations into executable plans that are distributed across devices and executed by the runtime.

```mermaid
graph TD
    Job["Job"] --> OpGraph["OpGraph"]
    OpGraph --> TaskGraph["TaskGraph"]
    
    subgraph "Compilation"
        TaskGraph -->|"ProduceAllRegstsAndBindEdges"| TG1["TaskGraph"]
        TG1 -->|"ConsumeAllRegsts"| TG2["TaskGraph"]
        TG2 -->|"Build"| TG3["TaskGraph"]
        TG3 -->|"EnableInplaceMemSharing"| TG4["TaskGraph"]
        TG4 -->|"MergeChain"| TG5["TaskGraph"]
    end
    
    TG5 --> Plan["Plan"]
    Plan --> Runtime["Runtime"]
    
    subgraph "Execution"
        Runtime -->|"adds tasks to"| ThreadMgr["ThreadManager"]
        ThreadMgr -->|"manages"| Threads["Threads"]
        Threads -->|"execute"| Actors["Actors"]
        Actors -->|"dispatch"| Kernels["Kernels"]
        Actors -->|"access"| RegstMgr["Register Manager"]
        RegstMgr -->|"manages"| Regst["Registers/Blobs"]
        Kernels -->|"read/write"| Regst
    end
```

The compilation and execution pipeline involves:
1. **Job Creation**: Define computational tasks
2. **OpGraph Construction**: Build a graph of operations
3. **TaskGraph Creation**: Break operations into executable tasks
4. **Plan Generation**: Optimize for memory, device placement, etc.
5. **Runtime Execution**: Execute the plan using an actor-based system

The Job System is implemented in:
- `oneflow/core/job/job_desc.h`: Job description
- `oneflow/core/job/oneflow.cpp`: Main runtime implementation
- `oneflow/core/job/runtime.cpp`: Plan execution

Sources:
- [oneflow/core/job/oneflow.cpp:150-350]()
- [oneflow/core/job/job_desc.h:1-50]()
- [oneflow/core/job/job_conf.proto:1-50]()
- [oneflow/core/job/runtime.cpp:1-50]()

## Distributed Execution Model (SBP)

OneFlow introduces the SBP (Split, Broadcast, Partial-sum) concept to handle distributed tensor partitioning and parallel execution:

```mermaid
graph TD
    subgraph "SBP Signatures"
        Split["Split(axis)"]
        Broadcast["Broadcast"]
        PartialSum["PartialSum"]
    end
    
    subgraph "Global Tensors"
        GT["GlobalTensor"]
        P0["Placement(device=0)"]
        P1["Placement(device=1)"]
    end
    
    GT -->|"placed on"| P0
    GT -->|"placed on"| P1
    
    Split -->|"describes how<br>tensor is partitioned"| GT
    Broadcast -->|"describes how<br>tensor is partitioned"| GT
    PartialSum -->|"describes how<br>tensor is partitioned"| GT
```

SBP concepts:
- **Split**: Tensor is split along a specified dimension across devices
- **Broadcast**: Tensor is replicated on all devices
- **Partial-sum**: Each device holds a partial result that should be summed

This distribution mechanism enables efficient parallel execution of deep learning models across multiple devices and nodes without requiring users to manually manage data distributions.

Sources:
- [oneflow/core/job/sbp_parallel.proto]()
- [oneflow/core/operator/operator.cpp:350-500]()
- [oneflow/core/job/oneflow.cpp:350-450]()

## Functional API and Neural Network Modules

OneFlow provides a comprehensive set of tensor operations through its functional API and neural network modules:

```mermaid
graph TD
    subgraph "Functional API"
        FunctionalOps["Functional Operations<br>(add, mul, conv, etc.)"]
        AutogradFunctions["Autograd Functions"]
    end
    
    subgraph "Neural Network Modules"
        NNModules["nn.Module"]
        Layers["nn.Layers<br>(Conv, Linear, etc.)"]
        Activations["nn.Activations<br>(ReLU, Sigmoid, etc.)"]
        Loss["nn.Loss<br>(CrossEntropy, MSE, etc.)"]
    end
    
    FunctionalOps -->|"implemented as"| CPPFunctors["C++ Functors"]
    NNModules -->|"uses"| FunctionalOps
    Layers -->|"defined using"| NNModules
    Activations -->|"defined using"| NNModules
    Loss -->|"defined using"| NNModules
    AutogradFunctions -->|"enables"| Backprop["Backpropagation"]
```

The functional API provides:
- Basic tensor operations (add, mul, div, etc.)
- Advanced mathematical functions (sin, cos, exp, etc.)
- Neural network operations (conv, pool, batch_norm, etc.)
- Utility functions (reshape, transpose, etc.)

Neural network modules provide higher-level constructs:
- Base module system for building networks
- Common layers (Conv, Linear, BatchNorm, etc.)
- Activation functions (ReLU, Sigmoid, Tanh, etc.)
- Loss functions (CrossEntropy, MSE, etc.)

Sources:
- [oneflow/core/functional/functional_api.yaml:100-800]()
- [oneflow/core/functional/impl/nn_functor.cpp:1-200]()
- [oneflow/core/functional/impl/math_functor.cpp:1-200]()
- [python/oneflow/__init__.py:98-238]()

## Python API and Integration

OneFlow provides a comprehensive Python API that mirrors the PyTorch API for ease of use:

```mermaid
graph TD
    subgraph "Python API"
        PyTensor["oneflow.Tensor"]
        PyModule["oneflow.nn.Module"]
        PyOptim["oneflow.optim"]
        PyFunctional["oneflow.functional"]
    end
    
    subgraph "C++ Binding"
        PyBind["PyBind11 Bindings"]
        CPPTensor["C++ Tensor"]
        CPPOps["C++ Operations"]
    end
    
    PyTensor -->|"binds to"| CPPTensor
    PyFunctional -->|"binds to"| CPPOps
    PyTensor -->|"used in"| PyModule
    PyModule -->|"optimized by"| PyOptim
    
    CPPTensor -->|"exposed via"| PyBind
    CPPOps -->|"exposed via"| PyBind
```

The Python API components include:
- Tensor creation and manipulation
- Neural network modules and layers
- Optimizers and loss functions
- Utilities for model training and evaluation
- Device management (CPU/GPU)
- Static graph compilation

Key Python files include:
- `python/oneflow/__init__.py`: Main package initialization
- `python/oneflow/framework/tensor.py`: Tensor implementation
- `oneflow/api/python/`: C++ to Python bindings

Sources:
- [python/oneflow/__init__.py:1-100]()
- [python/oneflow/framework/tensor.py:1-100]()
- [python/oneflow/framework/docstr/tensor.py:1-50]()
- [cmake/oneflow.cmake:380-450]()

## Build System and Dependencies

OneFlow uses CMake as its build system and has several key dependencies:

```mermaid
graph TD
    subgraph "Build System"
        CMake["CMake"]
        ThirdParty["Third Party"]
        OneFlowLib["OneFlow Library"]
        PythonWhl["Python Wheel"]
    end
    
    subgraph "Dependencies"
        Protobuf["Protobuf"]
        CUDA["CUDA (optional)"]
        MLIR["MLIR (optional)"]
        OpenMP["OpenMP (optional)"]
        Eigen["Eigen"]
        GLOG["GLOG"]
    end
    
    CMake -->|"configures"| ThirdParty
    CMake -->|"builds"| OneFlowLib
    CMake -->|"packages"| PythonWhl
    
    ThirdParty -->|"includes"| Protobuf
    ThirdParty -->|"includes"| Eigen
    ThirdParty -->|"includes"| GLOG
    
    OneFlowLib -->|"uses"| ThirdParty
    OneFlowLib -->|"uses"| CUDA
    OneFlowLib -->|"uses"| MLIR
    OneFlowLib -->|"uses"| OpenMP
    
    PythonWhl -->|"includes"| OneFlowLib
```

The build system handles:
- Dependency management and configuration
- Platform-specific optimizations
- CUDA integration (when enabled)
- Python bindings generation
- Package creation for distribution

Key build files include:
- `CMakeLists.txt`: Main build configuration
- `cmake/oneflow.cmake`: OneFlow-specific build configuration
- `cmake/third_party.cmake`: Third-party dependency management

Sources:
- [CMakeLists.txt:1-170]()
- [cmake/oneflow.cmake:1-100]()
- [cmake/third_party.cmake:1-50]()
- [.github/workflows/test.yml:1-50]()
- [.github/workflows/release.yml:1-50]()

## CI/CD and Testing

OneFlow maintains robust CI/CD pipelines for testing and releasing the framework:

```mermaid
graph TD
    subgraph "CI Workflows"
        PR["Pull Request"]
        Build["Build OneFlow"]
        Test["Test Suite"]
        Format["Code Format Check"]
        License["License Check"]
    end
    
    subgraph "Release Process"
        Release["Release Workflow"]
        BuildWheels["Build Wheels"]
        PublishPyPI["Publish to PyPI"]
        PublishDockerHub["Publish Docker Image"]
    end
    
    PR -->|"triggers"| Format
    PR -->|"triggers"| License
    PR -->|"triggers"| Build
    Build -->|"enables"| Test
    
    Release -->|"triggers"| BuildWheels
    BuildWheels -->|"enables"| PublishPyPI
    BuildWheels -->|"enables"| PublishDockerHub
```

The testing framework includes:
- Unit tests for core components
- Integration tests for system behavior
- Performance tests for optimization
- Compatibility tests with PyTorch

CI/CD is implemented with GitHub Actions in:
- `.github/workflows/test.yml`: Main CI workflow
- `.github/workflows/release.yml`: Release workflow
- `.github/workflows/simple.yml`: Simple CI for quick checks

Sources:
- [.github/workflows/test.yml:1-100]()
- [.github/workflows/release.yml:1-90]()
- [.github/workflows/simple.yml:1-50]()

## Summary

OneFlow is a comprehensive deep learning framework with a layered architecture:
- User-friendly Python API similar to PyTorch
- Powerful tensor and operator systems
- Efficient compilation and execution pipeline
- Advanced distributed training capabilities via SBP
- Static graph compilation for optimization

This overview provides an entry point for understanding the codebase structure. For more details on specific components, refer to the corresponding wiki pages:
- For the Tensor System, see [3](#3)
- For the Operator System, see [4](#4)
- For Neural Networks, see [5](#5)
- For the Compilation Pipeline, see [2.1](#2.1)
- For the Execution Model, see [2.2](#2.2)

Sources:
- [README.md:1-50]()
- [python/oneflow/__init__.py:1-50]()
- [oneflow/core/job/oneflow.cpp:1-50]()

---

