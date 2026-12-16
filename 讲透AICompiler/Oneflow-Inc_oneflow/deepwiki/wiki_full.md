# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/cuda.rst](docs/source/cuda.rst)
- [oneflow/api/python/env/env.cpp](oneflow/api/python/env/env.cpp)
- [oneflow/api/python/env/env.h](oneflow/api/python/env/env.h)
- [oneflow/api/python/framework/random_generator.cpp](oneflow/api/python/framework/random_generator.cpp)
- [oneflow/core/framework/random_generator.cpp](oneflow/core/framework/random_generator.cpp)
- [oneflow/core/framework/random_generator.h](oneflow/core/framework/random_generator.h)
- [oneflow/core/graph/exec_graph.cpp](oneflow/core/graph/exec_graph.cpp)
- [oneflow/core/graph/exec_graph.h](oneflow/core/graph/exec_graph.h)
- [oneflow/core/graph/op_graph.cpp](oneflow/core/graph/op_graph.cpp)
- [oneflow/core/graph/op_graph.h](oneflow/core/graph/op_graph.h)
- [oneflow/core/job/cluster_instruction.cpp](oneflow/core/job/cluster_instruction.cpp)
- [oneflow/core/job/cluster_instruction.h](oneflow/core/job/cluster_instruction.h)
- [oneflow/core/job/cluster_instruction.proto](oneflow/core/job/cluster_instruction.proto)
- [oneflow/core/job/env.proto](oneflow/core/job/env.proto)
- [oneflow/core/job/env_global_objects_scope.cpp](oneflow/core/job/env_global_objects_scope.cpp)
- [oneflow/core/job/env_global_objects_scope.h](oneflow/core/job/env_global_objects_scope.h)
- [oneflow/core/job/graph_scope_vars.cpp](oneflow/core/job/graph_scope_vars.cpp)
- [oneflow/core/job/graph_scope_vars.h](oneflow/core/job/graph_scope_vars.h)
- [oneflow/core/job/job.proto](oneflow/core/job/job.proto)
- [oneflow/core/job/job_build_and_infer_ctx.cpp](oneflow/core/job/job_build_and_infer_ctx.cpp)
- [oneflow/core/job/job_build_and_infer_ctx.h](oneflow/core/job/job_build_and_infer_ctx.h)
- [oneflow/core/job/job_build_and_infer_ctx_mgr.cpp](oneflow/core/job/job_build_and_infer_ctx_mgr.cpp)
- [oneflow/core/job/job_build_and_infer_ctx_mgr.h](oneflow/core/job/job_build_and_infer_ctx_mgr.h)
- [oneflow/core/job/job_conf.proto](oneflow/core/job/job_conf.proto)
- [oneflow/core/job/job_desc.cpp](oneflow/core/job/job_desc.cpp)
- [oneflow/core/job/job_desc.h](oneflow/core/job/job_desc.h)
- [oneflow/core/job/oneflow.cpp](oneflow/core/job/oneflow.cpp)
- [oneflow/core/job/oneflow.h](oneflow/core/job/oneflow.h)
- [oneflow/core/job/runtime.cpp](oneflow/core/job/runtime.cpp)
- [oneflow/core/job/session.cpp](oneflow/core/job/session.cpp)
- [oneflow/core/job/session.h](oneflow/core/job/session.h)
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
- [oneflow/user/kernels/distributions/distribution_template_util.cuh](oneflow/user/kernels/distributions/distribution_template_util.cuh)
- [oneflow/user/kernels/random_mask_generator.cpp](oneflow/user/kernels/random_mask_generator.cpp)
- [oneflow/user/kernels/random_mask_generator.cu](oneflow/user/kernels/random_mask_generator.cu)
- [oneflow/user/kernels/random_seed_util.cpp](oneflow/user/kernels/random_seed_util.cpp)
- [oneflow/user/kernels/random_seed_util.h](oneflow/user/kernels/random_seed_util.h)
- [python/oneflow/cuda/__init__.py](python/oneflow/cuda/__init__.py)
- [python/oneflow/cuda/_utils.py](python/oneflow/cuda/_utils.py)
- [python/oneflow/cuda/random.py](python/oneflow/cuda/random.py)
- [python/oneflow/framework/generator.py](python/oneflow/framework/generator.py)
- [python/oneflow/test/graph/test_graph_normal_inplace.py](python/oneflow/test/graph/test_graph_normal_inplace.py)
- [python/oneflow/test/misc/test_env_cuda.py](python/oneflow/test/misc/test_env_cuda.py)
- [python/oneflow/test/modules/test_generator.py](python/oneflow/test/modules/test_generator.py)

</details>



This page provides a comprehensive overview of OneFlow's core architecture - how the system is structured, how data flows through it, and how it compiles and executes deep learning computations. This document focuses on the foundational components and their interactions in the OneFlow distributed deep learning framework.

## High-Level Architecture Overview

OneFlow's architecture is organized into three primary layers, with specific systems handling different aspects of the deep learning workflow.

```mermaid
graph TD
    subgraph "User Interface"
        PythonAPI["Python API"]
        TensorOps["Tensor Operations"]
        NNModules["Neural Network Modules"]
        StaticGraph["Static Graph (nn.Graph)"]
    end
    
    subgraph "Core Engine"
        Tensors["Tensor System"]
        Operators["Operator System"]
        Kernels["Kernel System"]
        Autograd["Autograd System"]
        JobCompilation["Job Compilation"]
        RuntimeExec["Runtime Execution"]
    end
    
    subgraph "Infrastructure"
        BuildSystem["Build System"]
        MemoryMgmt["Memory Management"]
        EnvInit["Environment Initialization"]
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

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class PythonAPI,TensorOps,NNModules,StaticGraph,Tensors,Operators,Kernels,Autograd,JobCompilation,RuntimeExec,BuildSystem,MemoryMgmt,EnvInit plain
```

Sources: [oneflow/core/operator/operator.h](), [oneflow/core/job/job_build_and_infer_ctx.h](), [oneflow/core/job/runtime.cpp](), [oneflow/core/kernel/kernel.h]()

### Logical Execution Flow

The following diagram illustrates the logical flow of execution in OneFlow, from defining a model to executing it:

```mermaid
flowchart LR
    subgraph "Model Definition"
        PythonAPI["Python API"] --> NNModules["nn.Module"]
        NNModules --> StaticGraph["nn.Graph"]
    end
    
    subgraph "Compilation"
        StaticGraph --> Job["Job"]
        Job --> OpGraph["OpGraph"]
        OpGraph --> TaskGraph["TaskGraph"]
        TaskGraph --> Plan["Plan"]
    end
    
    subgraph "Execution"
        Plan --> Runtime["Runtime"]
        Runtime --> ThreadMgr["ThreadManager"]
        ThreadMgr --> Actors["Actors"]
        Actors --> Kernels["Kernels"]
        Kernels --> Regst["Registers/Blobs"]
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class PythonAPI,NNModules,StaticGraph,Job,OpGraph,TaskGraph,Plan,Runtime,ThreadMgr,Actors,Kernels,Regst plain
```

Sources: [oneflow/core/job/oneflow.cpp](), [oneflow/core/job/job_build_and_infer_ctx.cpp](), [oneflow/core/graph/op_graph.cpp](), [oneflow/core/job/runtime.cpp]()

## Component Hierarchy and Core Concepts

### Job System

The Job is the top-level abstraction in OneFlow, representing a complete computation graph:

```mermaid
classDiagram
    class Job {
        DLNetConf net
        Placement placement
        JobConfigProto job_conf
        JobParallelViewConf job_parallel_view_conf
        JobHelperConf helper
    }
    
    class OperatorConf {
        string name
        string device_tag
        repeated string ctrl_in_op_name
        oneof op_type
    }
    
    class JobDesc {
        int64_t job_id()
        string job_name()
        DataType DefaultDataType()
        bool IsTrain()
    }
    
    Job --> OperatorConf : contains
    Job --> JobDesc : describes
    
    class OpNode {
        Symbol~ParallelDesc~ parallel_desc_
        shared_ptr~Operator~ op_
        HashSet~string~ ibns_
        HashMap~LogicalBlobId, OpNode*~ lbi2source_node_
    }
    
    class OpGraph {
        vector~string~ op_names_
        HashMap~string, OpNode*~ op_name2op_node_
    }
    
    OpGraph --> OpNode : contains

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Job,OperatorConf,JobDesc,OpNode,OpGraph plain
```

Sources: [oneflow/core/job/job.proto](), [oneflow/core/job/job_desc.h](), [oneflow/core/graph/op_graph.h]()

The Job contains:
- A network of operators (`net`)
- Placement information about where operators will run (`placement`)
- Configuration parameters (`job_conf`)
- Parallel execution view information (`job_parallel_view_conf`)
- Helper configurations for compilation (`helper`)

### Operator System

Operators are the fundamental computational units in OneFlow:

```mermaid
classDiagram
    class Operator {
        shared_ptr~OperatorConf~ op_conf_
        DeviceType device_type_
        PbRpf~string~ input_bns_
        PbRpf~string~ output_bns_
        PbRpf~string~ tmp_bns_
        
        LogicalBlobId BnInOp2Lbi(string)
        Maybe~void~ InferLogicalOutBlobDescs()
        Maybe~void~ InferBlobDescsIf()
    }
    
    class OperatorConf {
        string name
        string device_tag
        oneof op_type
    }
    
    class UserOpConf {
        string op_type_name
        map<string, AttrValue> attr
        map<string, string> input
        map<string, string> output
    }
    
    class BoxingOpConf {
        LogicalBlobId lbi
        int32 in_num
        int32 out_num
        oneof in_box
        oneof out_box
    }
    
    Operator --> OperatorConf : contains
    OperatorConf --> UserOpConf : may contain
    OperatorConf --> BoxingOpConf : may contain

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Operator,OperatorConf,UserOpConf,BoxingOpConf plain
```

Sources: [oneflow/core/operator/operator.h](), [oneflow/core/operator/op_conf.proto]()

The Operator class:
- Contains an `OperatorConf` that defines its behavior
- Has input, output, and temporary "blob names" (`input_bns_`, `output_bns_`, `tmp_bns_`)
- Maps blob names to Logical Blob IDs (`BnInOp2Lbi`)
- Infers the shapes and data types of output blobs

### Kernel System

Kernels implement the actual computation for operators:

```mermaid
classDiagram
    class Kernel {
        KernelConf kernel_conf_
        
        void Init(KernelConf, KernelContext*)
        void Launch(KernelContext*) const
        void Forward(KernelContext*) const
        void ForwardHeader(KernelContext*) const
        virtual void ForwardDataContent(KernelContext*) const
    }
    
    class KernelConf {
        DataType data_type
        bool all_blobs_are_static
        DTypeSignature dtype_signature
        ParallelContext parallel_ctx
        OpAttribute op_attribute
        oneof kernel_type
    }
    
    class UserKernelConf {
        map<string, BlobDescProto> bn_in_op2blob_desc
    }
    
    Kernel --> KernelConf : contains
    KernelConf --> UserKernelConf : may contain

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Kernel,KernelConf,UserKernelConf plain
```

Sources: [oneflow/core/kernel/kernel.h](), [oneflow/core/kernel/kernel.cpp](), [oneflow/core/kernel/kernel.proto]()

The Kernel class:
- Is initialized with a `KernelConf` that configures its behavior
- Has a `Launch` method that performs the computation
- Forward method splits into `ForwardHeader` (for shape inference) and `ForwardDataContent` (for actual computation)

### Compilation Pipeline

OneFlow's compilation pipeline transforms a Job into an executable Plan:

```mermaid
flowchart LR
    subgraph "Compilation Steps"
        Job[("Job\n(OperatorConf)")]
        OpGraph["OpGraph\n(OpNode, OpEdge)"]
        TaskGraph["TaskGraph\n(TaskNode)"]
        Plan["Plan\n(TaskProto)"]
        
        Job -->|"Build and Infer"| OpGraph
        OpGraph -->|"Convert to Tasks"| TaskGraph
        TaskGraph -->|"Optimize and Build"| Plan
    end
    
    subgraph "Task Graph Optimization"
        TG1["ProduceAllRegsts"]
        TG2["ConsumeAllRegsts"]
        TG3["Build"]
        TG4["EnableInplaceMem"]
        TG5["MergeChain"]
        
        TG1 --> TG2 --> TG3 --> TG4 --> TG5
    end
    
    TaskGraph --- TG1

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Job,OpGraph,TaskGraph,Plan,TG1,TG2,TG3,TG4,TG5 plain
```

Sources: [oneflow/core/job/oneflow.cpp:185-202](), [oneflow/core/graph/op_graph.cpp]()

The compilation process involves:
1. Creating an OpGraph that represents data dependencies between operators
2. Transforming the OpGraph into a TaskGraph that represents execution units
3. Optimizing the TaskGraph (register allocation, memory sharing, etc.)
4. Building a Plan that can be executed by the runtime

### Execution Model

OneFlow uses an actor-based execution model:

```mermaid
flowchart TB
    subgraph "Runtime System"
        Plan["Plan"]
        Runtime["Runtime"]
        ThreadMgr["ThreadManager"]
        Threads["Threads"]
        
        Plan --> Runtime
        Runtime -->|"Manage"| ThreadMgr
        ThreadMgr -->|"Manage"| Threads
    end
    
    subgraph "Execution Units"
        Actors["Actors"]
        Kernels["Kernels"]
        Blobs["Blobs"]
        RegstMgr["RegisterManager"]
        
        Threads -->|"Execute"| Actors
        Actors -->|"Launch"| Kernels
        Actors -->|"Access"| RegstMgr
        RegstMgr -->|"Manage"| Blobs
        Kernels -->|"Read/Write"| Blobs
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Plan,Runtime,ThreadMgr,Threads,Actors,Kernels,Blobs,RegstMgr plain
```

Sources: [oneflow/core/job/runtime.cpp](), [oneflow/core/thread/thread_manager.cpp](), [oneflow/core/register/blob.h]()

The execution model consists of:
1. A Runtime that executes a Plan
2. A ThreadManager that manages threads for execution
3. Actors that perform computations
4. Kernels that implement specific operations
5. Blobs that store tensor data
6. A RegisterManager that manages memory for blobs

### Data Representation: Blob System

Blobs are OneFlow's fundamental data structure for tensors:

```mermaid
classDiagram
    class Blob {
        BlobAccessChecker* blob_access_checker_
        MemoryCase mem_case_
        BlobDesc* blob_desc_
        void* dptr_
        char* header_ptr_
        int64_t storage_offset_
        
        T* dptr~T~() const
        T* mut_dptr~T~()
        ShapeView shape() const
        MutShapeView* mut_shape_view()
    }
    
    class BlobDesc {
        Symbol~Shape~ shape_
        Symbol~Stride~ stride_
        DataType data_type_
        MemoryFormat memory_format_
        bool is_dynamic_
        
        const Shape& shape() const
        const Stride& stride() const
        size_t ByteSizeOfBlobBody() const
    }
    
    Blob --> BlobDesc : references

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Blob,BlobDesc plain
```

Sources: [oneflow/core/register/blob.h](), [oneflow/core/register/blob.cpp](), [oneflow/core/register/blob_desc.h](), [oneflow/core/register/blob_desc.cpp]()

The Blob system consists of:
- `Blob`: Contains data pointer and metadata
- `BlobDesc`: Describes the shape, stride, data type, and memory format
- Access mechanisms for both header (metadata) and body (tensor data)

## Distributed Execution and Parallelism

OneFlow employs sophisticated parallelism strategies through its SBP (Split, Broadcast, Partial) system:

```mermaid
classDiagram
    class ParallelDesc {
        DeviceType device_type
        Symbol~Shape~ hierarchy
        HashMap~int64_t, HashSet~int64_t~~ machine_id2device_id_set_
        
        int64_t parallel_num() const
        DeviceType device_type() const
    }
    
    class SbpParallel {
        oneof parallel_type {
            SplitParallel split_parallel
            BroadcastParallel broadcast_parallel
            PartialParallel partial_parallel
        }
    }
    
    class NdSbp {
        repeated SbpParallel sbp_parallel
    }
    
    class OpNode {
        SbpParallel SbpParallel4Lbi(LogicalBlobId)
        NdSbp NdSbp4Lbi(LogicalBlobId)
    }
    
    OpNode --> ParallelDesc : has
    OpNode --> SbpParallel : uses
    OpNode --> NdSbp : uses
    NdSbp --> SbpParallel : contains

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class ParallelDesc,SbpParallel,NdSbp,OpNode plain
```

Sources: [oneflow/core/job/sbp_parallel.proto](), [oneflow/core/graph/op_graph.h](), [oneflow/core/graph/op_graph.cpp]()

The distributed execution model uses:
- `ParallelDesc`: Describes how operators are distributed across devices
- `SbpParallel`: Defines data parallelism strategy (Split, Broadcast, or Partial)
- `NdSbp`: Extends SBP to multi-dimensional parallelism
- Boxing operations for communication between different parallelism strategies

## Compilation Pipeline in Detail

The compilation process transforms high-level operations into executable tasks:

### 1. Job Building and Inference

```mermaid
flowchart TD
    subgraph "Job Building"
        OpConf["OperatorConf\n(User Definition)"]
        Job["Job\n(Network of Operators)"]
        JobCtx["JobBuildAndInferCtx"]
        
        OpConf -->|"AddOp"| JobCtx
        JobCtx -->|"Builds"| Job
    end
    
    subgraph "Shape and Type Inference"
        LBDesc["Logical Blob Descriptors"]
        ParallelDesc["Parallel Descriptors"]
        SbpSignature["SBP Signatures"]
        
        JobCtx -->|"Infers"| LBDesc
        JobCtx -->|"Assigns"| ParallelDesc
        JobCtx -->|"Infers"| SbpSignature
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class OpConf,Job,JobCtx,LBDesc,ParallelDesc,SbpSignature plain
```

Sources: [oneflow/core/job/job_build_and_infer_ctx.cpp](), [oneflow/core/job/job_build_and_infer_ctx.h]()

The job building process:
1. Adds operators to the job
2. Infers shapes and data types for all tensors (logical blobs)
3. Assigns parallel execution strategies
4. Builds a complete Job ready for further compilation

### 2. OpGraph Construction

```mermaid
flowchart TD
    subgraph "OpGraph Construction"
        Job["Job"]
        OpGraphObj["OpGraph"]
        OpNodes["OpNodes"]
        OpEdges["OpEdges"]
        
        Job -->|"InitNodes"| OpNodes
        Job -->|"InitEdges"| OpEdges
        OpNodes --> OpGraphObj
        OpEdges --> OpGraphObj
    end
    
    subgraph "Operator Inference"
        LogicalBlobDesc["Logical Blob Descriptors"]
        TimeShape["Time Shape"]
        
        OpGraphObj -->|"InferLogicalBlobDesc"| LogicalBlobDesc
        OpGraphObj -->|"InferTimeShape"| TimeShape
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Job,OpGraphObj,OpNodes,OpEdges,LogicalBlobDesc,TimeShape plain
```

Sources: [oneflow/core/graph/op_graph.cpp:183-206]()

The OpGraph construction:
1. Creates OpNode for each operator in the Job
2. Connects OpNodes with OpEdges based on data dependencies
3. Performs additional inference on the complete graph
4. Checks that the graph is a directed acyclic graph (DAG)

### 3. Compilation to Plan

```mermaid
flowchart TD
    subgraph "Compile Process"
        OpGraph["OpGraph"]
        TaskGraph["TaskGraph"]
        Plan["Plan"]
        
        OpGraph -->|"Convert"| TaskGraph
        TaskGraph -->|"Compile"| Plan
    end
    
    subgraph "Plan Distribution"
        MasterPlan["Master Plan"]
        WorkerPlans["Worker Plans"]
        PushPlan["PushPlan"]
        PullPlan["PullPlan"]
        
        Plan -->|"Master builds"| MasterPlan
        MasterPlan -->|"Distribute"| PushPlan
        PushPlan --> WorkerPlans
        WorkerPlans -->|"Workers load"| PullPlan
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class OpGraph,TaskGraph,Plan,MasterPlan,WorkerPlans,PushPlan,PullPlan plain
```

Sources: [oneflow/core/job/oneflow.cpp:101-184]()

The compilation to Plan:
1. Converts the OpGraph to a TaskGraph with executable tasks
2. Compiles the TaskGraph to a Plan
3. The master process distributes the Plan to worker processes
4. Each worker pulls its portion of the Plan

## Runtime Execution Model

The runtime system executes the compiled Plan:

```mermaid
flowchart TD
    subgraph "Runtime Initialization"
        Plan["Plan"]
        Runtime["Runtime"]
        RegstMgr["Register Manager"]
        ThreadMgr["Thread Manager"]
        Tasks["Task Protos"]
        
        Plan -->|"Initialize"| Runtime
        Runtime -->|"Add Plan"| RegstMgr
        Runtime -->|"Add Threads"| ThreadMgr
        Plan -->|"Extract"| Tasks
    end
    
    subgraph "Actor Execution"
        HandoutTasks["Handout Tasks"]
        ConstructActors["Construct Actors"]
        StartActors["Start Actors"]
        
        Tasks -->|"Distribute"| HandoutTasks
        HandoutTasks -->|"Build"| ConstructActors
        ConstructActors -->|"Command"| StartActors
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Plan,Runtime,RegstMgr,ThreadMgr,Tasks,HandoutTasks,ConstructActors,StartActors plain
```

Sources: [oneflow/core/job/runtime.cpp:62-116]()

The runtime execution:
1. Initializes the Runtime with a Plan
2. Sets up the Register Manager for memory management
3. Sets up the Thread Manager for task execution
4. Hands out tasks to threads
5. Constructs actors to execute the tasks
6. Starts execution by sending commands to source actors

### Actor System

Actors are the execution units that perform computations:

```mermaid
flowchart LR
    subgraph "Actor Architecture"
        Actor["Actor"]
        Kernel["Kernel"]
        RegstMgr["Register Manager"]
        Regst["Register (Blob Container)"]
        Blob["Blob (Tensor Data)"]
        
        Actor -->|"Uses"| Kernel
        Actor -->|"Accesses"| RegstMgr
        RegstMgr -->|"Manages"| Regst
        Regst -->|"Contains"| Blob
        Kernel -->|"Operates on"| Blob
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Actor,Kernel,RegstMgr,Regst,Blob plain
```

Sources: [oneflow/core/kernel/kernel.cpp](), [oneflow/core/register/blob.h]()

The actor system:
1. Actors receive messages through a message-passing system
2. They use kernels to perform computations on blobs
3. Blobs are contained in registers managed by the Register Manager
4. After computation, actors send messages to downstream actors

## Memory Management

OneFlow uses a sophisticated memory management system:

```mermaid
flowchart TD
    subgraph "Memory Management"
        RegstMgr["Register Manager"]
        MemAlloc["Memory Allocator"]
        MemBlocks["Memory Blocks"]
        Chunks["Memory Chunks"]
        
        RegstMgr -->|"Uses"| MemAlloc
        MemAlloc -->|"Manages"| MemBlocks
        MemBlocks -->|"Contains"| Chunks
    end
    
    subgraph "Blob Memory Layout"
        Blob["Blob"]
        Header["Header (Shape)"]
        Body["Body (Tensor Data)"]
        
        Blob -->|"Contains"| Header
        Blob -->|"Contains"| Body
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class RegstMgr,MemAlloc,MemBlocks,Chunks,Blob,Header,Body plain
```

Sources: [oneflow/core/register/blob.h](), [oneflow/core/register/blob_desc.cpp:97-117]()

The memory management system:
1. Allocates memory blocks for registers
2. Efficiently reuses memory through memory sharing algorithms
3. Manages blob memory layout with header (metadata) and body (tensor data)
4. Aligns memory to optimize performance

## Summary

OneFlow's architecture is designed to efficiently compile and execute deep learning computations across distributed systems. The architecture consists of:

1. A **Job system** that defines the computation graph
2. An **Operator system** that defines the computations
3. A **Kernel system** that implements the computations
4. A **Compilation pipeline** that transforms Jobs to Plans
5. A **Runtime system** with actor-based execution
6. A **Parallelism system** for distributed execution
7. A **Blob system** for tensor representation

This architecture enables OneFlow to efficiently execute deep learning models with a high degree of parallelism and optimization.

Sources: [oneflow/core/operator/operator.h](), [oneflow/core/job/job_build_and_infer_ctx.cpp](), [oneflow/core/graph/op_graph.cpp](), [oneflow/core/job/runtime.cpp](), [oneflow/core/kernel/kernel.h](), [oneflow/core/register/blob.h]()

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/graph.rst](docs/source/graph.rst)
- [oneflow/api/python/framework/instructions_builder.cpp](oneflow/api/python/framework/instructions_builder.cpp)
- [oneflow/api/python/framework/nn_graph.cpp](oneflow/api/python/framework/nn_graph.cpp)
- [oneflow/core/common/env_var/debug_mode.h](oneflow/core/common/env_var/debug_mode.h)
- [oneflow/core/framework/instructions_builder.cpp](oneflow/core/framework/instructions_builder.cpp)
- [oneflow/core/framework/instructions_builder.h](oneflow/core/framework/instructions_builder.h)
- [oneflow/core/framework/nn_graph.cpp](oneflow/core/framework/nn_graph.cpp)
- [oneflow/core/framework/nn_graph.h](oneflow/core/framework/nn_graph.h)
- [oneflow/core/framework/nn_graph_if.h](oneflow/core/framework/nn_graph_if.h)
- [oneflow/core/graph/copy_task_node.cpp](oneflow/core/graph/copy_task_node.cpp)
- [oneflow/core/graph/copy_task_node.h](oneflow/core/graph/copy_task_node.h)
- [oneflow/core/graph/normal_forward_compute_task_node.h](oneflow/core/graph/normal_forward_compute_task_node.h)
- [oneflow/core/graph/plan_task_graph.cpp](oneflow/core/graph/plan_task_graph.cpp)
- [oneflow/core/graph/plan_task_graph.h](oneflow/core/graph/plan_task_graph.h)
- [oneflow/core/graph/straighten_nodes.cpp](oneflow/core/graph/straighten_nodes.cpp)
- [oneflow/core/graph/straighten_nodes.h](oneflow/core/graph/straighten_nodes.h)
- [oneflow/core/graph/task_graph.cpp](oneflow/core/graph/task_graph.cpp)
- [oneflow/core/graph/task_graph.h](oneflow/core/graph/task_graph.h)
- [oneflow/core/graph/task_node.cpp](oneflow/core/graph/task_node.cpp)
- [oneflow/core/graph/task_node.h](oneflow/core/graph/task_node.h)
- [oneflow/core/job/cluster_instruction.cpp](oneflow/core/job/cluster_instruction.cpp)
- [oneflow/core/job/cluster_instruction.h](oneflow/core/job/cluster_instruction.h)
- [oneflow/core/job/cluster_instruction.proto](oneflow/core/job/cluster_instruction.proto)
- [oneflow/core/job/compiler.cpp](oneflow/core/job/compiler.cpp)
- [oneflow/core/job/compiler.h](oneflow/core/job/compiler.h)
- [oneflow/core/job/id_manager.cpp](oneflow/core/job/id_manager.cpp)
- [oneflow/core/job/id_manager.h](oneflow/core/job/id_manager.h)
- [oneflow/core/job/intra_job_mem_sharing_util.cpp](oneflow/core/job/intra_job_mem_sharing_util.cpp)
- [oneflow/core/job/intra_job_mem_sharing_util.h](oneflow/core/job/intra_job_mem_sharing_util.h)
- [oneflow/core/job/job_build_and_infer_ctx.cpp](oneflow/core/job/job_build_and_infer_ctx.cpp)
- [oneflow/core/job/job_build_and_infer_ctx.h](oneflow/core/job/job_build_and_infer_ctx.h)
- [oneflow/core/job/job_build_and_infer_ctx_mgr.cpp](oneflow/core/job/job_build_and_infer_ctx_mgr.cpp)
- [oneflow/core/job/job_build_and_infer_ctx_mgr.h](oneflow/core/job/job_build_and_infer_ctx_mgr.h)
- [oneflow/core/job/oneflow.h](oneflow/core/job/oneflow.h)
- [oneflow/core/job/plan.proto](oneflow/core/job/plan.proto)
- [oneflow/core/job/plan_util.cpp](oneflow/core/job/plan_util.cpp)
- [oneflow/core/job/plan_util.h](oneflow/core/job/plan_util.h)
- [oneflow/core/job/session.cpp](oneflow/core/job/session.cpp)
- [oneflow/core/job/session.h](oneflow/core/job/session.h)
- [oneflow/core/job/task.proto](oneflow/core/job/task.proto)
- [oneflow/core/job_rewriter/autograd.cpp](oneflow/core/job_rewriter/autograd.cpp)
- [oneflow/core/job_rewriter/autograd.h](oneflow/core/job_rewriter/autograd.h)
- [oneflow/core/job_rewriter/clip_by_global_norm_job_pass_state.h](oneflow/core/job_rewriter/clip_by_global_norm_job_pass_state.h)
- [oneflow/core/lazy/actor/actor.cpp](oneflow/core/lazy/actor/actor.cpp)
- [oneflow/core/lazy/actor/actor.h](oneflow/core/lazy/actor/actor.h)
- [oneflow/core/lazy/actor/actor_message.h](oneflow/core/lazy/actor/actor_message.h)
- [oneflow/core/lazy/actor/actor_message_bus.cpp](oneflow/core/lazy/actor/actor_message_bus.cpp)
- [oneflow/core/lazy/actor/actor_message_bus.h](oneflow/core/lazy/actor/actor_message_bus.h)
- [oneflow/core/lazy/actor/light_actor.cpp](oneflow/core/lazy/actor/light_actor.cpp)
- [oneflow/core/lazy/actor/register_slot.cpp](oneflow/core/lazy/actor/register_slot.cpp)
- [oneflow/core/lazy/actor/register_slot.h](oneflow/core/lazy/actor/register_slot.h)
- [oneflow/core/lazy/actor/repeat_actor.cpp](oneflow/core/lazy/actor/repeat_actor.cpp)
- [oneflow/core/register/register_desc.cpp](oneflow/core/register/register_desc.cpp)
- [oneflow/core/register/register_desc.h](oneflow/core/register/register_desc.h)
- [oneflow/core/register/register_desc.proto](oneflow/core/register/register_desc.proto)
- [oneflow/core/vm/lazy_job_instruction_policy.h](oneflow/core/vm/lazy_job_instruction_policy.h)
- [python/oneflow/nn/graph/graph_config.py](python/oneflow/nn/graph/graph_config.py)

</details>



This document provides an overview of OneFlow's compilation pipeline, which is the process of transforming a computational graph defined by the user into an executable plan. The compilation pipeline is a critical component in the OneFlow framework as it bridges the gap between high-level model definitions and low-level execution.

For information about the execution model that runs the compiled plan, see [Execution Model](#2.2).

## Overview of the Compilation Pipeline

The compilation pipeline in OneFlow transforms a Job (the user-defined computation) into a Plan (the executable representation). This transformation involves several key steps, from building an operator graph to optimizing the execution order and memory usage.

```mermaid
graph TD
    subgraph "Compilation Pipeline"
        UserCode["User Code"] --> OpGraph["Operator Graph"]
        OpGraph --> TaskGraph["Task Graph"]
        TaskGraph --> OptimizedTaskGraph["Optimized Task Graph"]
        OptimizedTaskGraph --> Plan["Executable Plan"]
    end
    
    subgraph "Optimization Steps"
        TaskGraphOptimization["Task Graph Optimization"] --> RegstProduction["Register Production"]
        RegstProduction --> RegstConsumption["Register Consumption"]
        RegstConsumption --> TaskBuild["Task Building"]
        TaskBuild --> EmptyRegstRemoval["Empty Register Removal"]
        EmptyRegstRemoval --> TimeShapeInference["Time Shape Inference"]
        TimeShapeInference --> ExecOrderDecision["Execution Order Decision"]
        ExecOrderDecision --> ChainMerging["Chain Merging"]
        ChainMerging --> MemSharing["Memory Sharing"]
    end
    
    TaskGraph -.-> TaskGraphOptimization
    OptimizedTaskGraph -.-> Plan
```

Sources: [oneflow/core/job/compiler.cpp:30-95](). [oneflow/core/graph/task_graph.cpp:521-637]().

## Building the Task Graph

The first major step in the compilation pipeline is converting an operator graph (OpGraph) into a task graph (TaskGraph). An OpGraph represents the logical computational graph defined by the user, while a TaskGraph represents the physical execution graph that will be scheduled on devices.

```mermaid
graph TD
    OpGraph["Operator Graph"] --> TaskGraph["Task Graph"]
    
    subgraph "Task Graph Construction"
        OpNode["OpNode"] --> TaskNodes["Multiple TaskNodes"]
        TaskNodes --> Connections["Establish Connections"]
        Connections --> Registers["Create Registers"]
    end
    
    OpGraph -.-> OpNode
    TaskNodes -.-> TaskGraph
```

### From OpNode to TaskNode

Each operator in the OpGraph is transformed into one or more task nodes in the TaskGraph. The type of task node created depends on the operator's type, placement, and other factors.

```mermaid
graph TD
    OpNode["OpNode"] --> |"GenCompTaskNode"| CompTaskNode["CompTaskNode"]
    CompTaskNode --> |"Parallelize"| TaskNodes["Multiple TaskNodes based on parallelism"]
    
    TaskNodes --> NormalForward["NormalForwardCompTaskNode"]
    TaskNodes --> CopyHd["CopyHdTaskNode"]
    TaskNodes --> CopyCommNet["CopyCommNetTaskNode"]
    TaskNodes --> OtherTypes["Other Task Types..."]
```

Sources: [oneflow/core/graph/task_graph.cpp:327-353](). [oneflow/core/graph/task_node.h:98-101]().

### Register Descriptors and Edges

As task nodes are created, they produce and consume register descriptors (RegstDesc) which describe the data that flows between tasks. TaskEdges connect task nodes and carry these registers.

```mermaid
graph TD
    subgraph "Task Node A"
        ProduceRegst["ProduceRegst"]
    end
    
    subgraph "Task Edge"
        Regst["RegstDesc"]
    end
    
    subgraph "Task Node B"
        ConsumeRegst["ConsumeRegst"]
    end
    
    ProduceRegst --> Regst
    Regst --> ConsumeRegst
```

Sources: [oneflow/core/graph/task_node.cpp:318-320](). [oneflow/core/graph/task_node.cpp:378-385]().

## Task Graph Optimizations

After building the initial task graph, OneFlow applies a series of optimizations to improve memory usage and execution efficiency.

### Register Production and Consumption

Each task node produces registers that will be consumed by other task nodes. The `ProduceAllRegstsAndBindEdges` and `ConsumeAllRegsts` methods are called on each task node to set up these relationships.

```mermaid
graph TD
    TaskNode1["Task Node 1"] --> |"Produces"| RegstA["Register A"]
    RegstA --> |"Consumed by"| TaskNode2["Task Node 2"]
    TaskNode2 --> |"Produces"| RegstB["Register B"]
    RegstB --> |"Consumed by"| TaskNode3["Task Node 3"]
```

Sources: [oneflow/core/job/compiler.cpp:43-44](). [oneflow/core/graph/task_node.h:84-85]().

### Execution Order Decision

OneFlow determines the execution order of tasks to ensure correct data dependencies and optimize for parallel execution using either a straightening algorithm or topological ordering.

```mermaid
graph TD
    TaskGraph["Task Graph"] --> |"DecideExecutionOrder"| OrderedTaskNodes["Ordered Task Nodes"]
    OrderedTaskNodes --> |"StraightenNodes"| OptimizedOrder["Optimized Execution Order"]
    OrderedTaskNodes --> |"InitOrderedTaskNodes"| SimpleOrder["Simple Topological Order"]
```

Sources: [oneflow/core/graph/task_graph.cpp:828-840](). [oneflow/core/graph/straighten_nodes.cpp]().

### Chain Merging

Tasks can be merged into chains for more efficient execution. This helps reduce the overhead of task scheduling and context switching.

```mermaid
graph TD
    subgraph "Before Chain Merging"
        T1["Task 1"] --> T2["Task 2"]
        T2 --> T3["Task 3"]
        T3 --> T4["Task 4"]
    end
    
    subgraph "After Chain Merging"
        Chain["Chain (Tasks 1-4)"]
    end
    
    BeforeMerging["Before Merging"] --> |"MergeChainAndAddOrderingCtrlEdgeInSameChain"| AfterMerging["After Merging"]
    
    BeforeMerging -.-> "Before Chain Merging"
    AfterMerging -.-> "After Chain Merging"
```

Sources: [oneflow/core/graph/task_graph.cpp:628-686](). [oneflow/core/job/compiler.cpp:50]().

### Memory Optimization

OneFlow optimizes memory usage by enabling inplace memory sharing when possible, which allows multiple operations to use the same memory buffer.

```mermaid
graph TD
    TaskGraph["Task Graph"] --> |"EnableInplaceMemSharing"| OptimizedTaskGraph["Memory-Optimized Task Graph"]
    
    subgraph "Memory Sharing Steps"
        GetSafeInplaceOpBlobArgList["Get Safe Inplace OpBlob ArgList"]
        SetTaskRegstInplaceInfo["Set Task Register Inplace Info"]
    end
    
    OptimizedTaskGraph -.-> GetSafeInplaceOpBlobArgList
    GetSafeInplaceOpBlobArgList --> SetTaskRegstInplaceInfo
```

Sources: [oneflow/core/graph/task_graph.cpp:810-826](). [oneflow/core/job/compiler.cpp:52]().

## Plan Generation

The final step in the compilation pipeline is converting the optimized task graph into an executable plan.

### Task Creation

Each task node in the task graph is converted into a TaskProto, which is added to the plan. This conversion includes all necessary information for execution, such as the task's ID, type, producer-consumer relationships, and memory requirements.

```mermaid
graph TD
    TaskNode["TaskNode"] --> |"ToProto"| TaskProto["TaskProto"]
    TaskProto --> |"Add to Plan"| Plan["Plan"]
```

Sources: [oneflow/core/job/compiler.cpp:57-79](). [oneflow/core/graph/task_node.cpp:239-269]().

### Memory Block Assignment

Memory blocks are assigned to registers, with optimizations for memory reuse and sharing.

```mermaid
graph TD
    Plan["Plan"] --> |"InferMemBlockId4MemReusedRegst"| Plan1["Plan with Reused Memory Blocks"]
    Plan1 --> |"MergeMemBlockIdByLogicalChainId"| Plan2["Plan with Merged Memory Blocks"]
    Plan2 --> |"SetUniqueMemBlockId4UnreusedMemRegst"| Plan3["Plan with All Memory Blocks"]
    Plan3 --> |"SetForceInplaceMemBlock"| FinalPlan["Final Plan with Optimized Memory"]
```

Sources: [oneflow/core/job/compiler.cpp:90-93](). [oneflow/core/job/intra_job_mem_sharing_util.cpp]().

## From Compilation to Execution

Once the compilation pipeline has produced an executable plan, the plan is passed to the runtime system for execution. The runtime system uses the plan to allocate memory, schedule tasks, and execute kernels on the appropriate devices.

```mermaid
graph TD
    Plan["Executable Plan"] --> Runtime["Runtime System"]
    Runtime --> ThreadManager["Thread Manager"]
    ThreadManager --> Actors["Task Actors"]
    Actors --> Kernels["Kernel Execution"]
    
    subgraph "Runtime Execution"
        Runtime
        ThreadManager
        Actors
        Kernels
    end
```

For more details on the execution model, see [Execution Model](#2.2).

Sources: [oneflow/core/job/plan_util.cpp](). [oneflow/core/lazy/actor/light_actor.cpp]().

## Compilation Pipeline API in Python

OneFlow provides a high-level API for users to compile and execute neural networks in static graph mode through the `nn.Graph` class.

```mermaid
graph TD
    NNGraph["nn.Graph"] --> |"__init__"| GraphConfig["GraphConfig"]
    NNGraph --> |"build()"| CompiledGraph["Compiled Graph"]
    CompiledGraph --> |"__call__()"| Execution["Execute Graph"]
    
    GraphConfig --> CompilationOptions["Compilation Options"]
    CompilationOptions --> EnableAMP["enable_amp()"]
    CompilationOptions --> EnableZero["enable_zero()"]
    CompilationOptions --> OtherOptions["Other Options..."]
```

Sources: [python/oneflow/nn/graph/graph_config.py:26-116](). [oneflow/core/framework/nn_graph.cpp]().

## Conclusion

OneFlow's compilation pipeline is a sophisticated system that transforms high-level model definitions into optimized executable plans. It involves several key steps:

1. Building a task graph from an operator graph
2. Optimizing the task graph for efficient execution and memory usage
3. Generating an executable plan with detailed task and memory information

This process enables OneFlow to achieve high performance while providing a user-friendly programming model.

Sources: [oneflow/core/job/compiler.cpp:30-95]().

---

# Page: Execution Model

# Execution Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/graph.rst](docs/source/graph.rst)
- [oneflow/api/python/framework/nn_graph.cpp](oneflow/api/python/framework/nn_graph.cpp)
- [oneflow/core/common/env_var/debug_mode.h](oneflow/core/common/env_var/debug_mode.h)
- [oneflow/core/framework/nn_graph.cpp](oneflow/core/framework/nn_graph.cpp)
- [oneflow/core/framework/nn_graph.h](oneflow/core/framework/nn_graph.h)
- [oneflow/core/framework/nn_graph_if.h](oneflow/core/framework/nn_graph_if.h)
- [oneflow/core/graph/plan_task_graph.cpp](oneflow/core/graph/plan_task_graph.cpp)
- [oneflow/core/graph/plan_task_graph.h](oneflow/core/graph/plan_task_graph.h)
- [oneflow/core/graph/straighten_nodes.cpp](oneflow/core/graph/straighten_nodes.cpp)
- [oneflow/core/graph/straighten_nodes.h](oneflow/core/graph/straighten_nodes.h)
- [oneflow/core/job/intra_job_mem_sharing_util.cpp](oneflow/core/job/intra_job_mem_sharing_util.cpp)
- [oneflow/core/job/intra_job_mem_sharing_util.h](oneflow/core/job/intra_job_mem_sharing_util.h)
- [oneflow/core/job/job.proto](oneflow/core/job/job.proto)
- [oneflow/core/job/job_conf.proto](oneflow/core/job/job_conf.proto)
- [oneflow/core/job/job_desc.cpp](oneflow/core/job/job_desc.cpp)
- [oneflow/core/job/job_desc.h](oneflow/core/job/job_desc.h)
- [oneflow/core/job/oneflow.cpp](oneflow/core/job/oneflow.cpp)
- [oneflow/core/job/plan_util.cpp](oneflow/core/job/plan_util.cpp)
- [oneflow/core/job/plan_util.h](oneflow/core/job/plan_util.h)
- [oneflow/core/job/runtime.cpp](oneflow/core/job/runtime.cpp)
- [oneflow/core/kernel/kernel_util.cpp](oneflow/core/kernel/kernel_util.cpp)
- [oneflow/core/kernel/kernel_util.h](oneflow/core/kernel/kernel_util.h)
- [oneflow/core/lazy/actor/actor.cpp](oneflow/core/lazy/actor/actor.cpp)
- [oneflow/core/lazy/actor/actor.h](oneflow/core/lazy/actor/actor.h)
- [oneflow/core/lazy/actor/actor_message.h](oneflow/core/lazy/actor/actor_message.h)
- [oneflow/core/lazy/actor/actor_message_bus.cpp](oneflow/core/lazy/actor/actor_message_bus.cpp)
- [oneflow/core/lazy/actor/actor_message_bus.h](oneflow/core/lazy/actor/actor_message_bus.h)
- [oneflow/core/lazy/actor/light_actor.cpp](oneflow/core/lazy/actor/light_actor.cpp)
- [oneflow/core/lazy/actor/register_slot.cpp](oneflow/core/lazy/actor/register_slot.cpp)
- [oneflow/core/lazy/actor/register_slot.h](oneflow/core/lazy/actor/register_slot.h)
- [oneflow/core/lazy/actor/repeat_actor.cpp](oneflow/core/lazy/actor/repeat_actor.cpp)
- [oneflow/core/thread/thread.cpp](oneflow/core/thread/thread.cpp)
- [oneflow/core/thread/thread.h](oneflow/core/thread/thread.h)
- [oneflow/core/thread/thread_manager.cpp](oneflow/core/thread/thread_manager.cpp)
- [oneflow/core/thread/thread_manager.h](oneflow/core/thread/thread_manager.h)
- [oneflow/core/vm/lazy_job_instruction_policy.h](oneflow/core/vm/lazy_job_instruction_policy.h)
- [python/oneflow/nn/graph/graph_config.py](python/oneflow/nn/graph/graph_config.py)

</details>



This page describes how OneFlow executes compiled computational graphs, focusing on its actor-based runtime system. It explains the components responsible for managing threads, scheduling tasks, and executing operations efficiently. For information about how graphs are compiled into executable plans, see [Compilation Pipeline](#2.1).

## Overview of OneFlow's Execution Model

OneFlow uses an actor-based execution model to run computational graphs. After a graph is compiled into a plan, the runtime system distributes tasks to execution threads, which create actors to execute the tasks. Actors communicate through message passing, creating a flexible and efficient execution environment.

```mermaid
flowchart TD
    subgraph "Plan" 
        Plan["Plan"]
        Tasks["Task Protobuf Messages"]
    end
    
    subgraph "Runtime System"
        ThreadMgr["ThreadManager"]
        Thread["Thread"]
        ActorMsgBus["ActorMsgBus"]
    end
    
    subgraph "Actor System"
        Actor["Actors"]
        Kernel["Kernels"]
    end
    
    subgraph "Memory Management"
        RegstMgr["RegisterManager"]
        MemAlloc["Memory Allocator"]
    end
    
    Plan --> Tasks
    Tasks --> ThreadMgr
    ThreadMgr --> Thread
    Thread --> Actor
    Actor --> Kernel
    Actor <--> ActorMsgBus
    Actor --> RegstMgr
    RegstMgr --> MemAlloc
```

Sources: [oneflow/core/job/runtime.cpp], [oneflow/core/thread/thread_manager.cpp], [oneflow/core/lazy/actor/actor.cpp]

## Runtime Initialization

The execution of a compiled plan starts with the creation of a Runtime object. The Runtime is responsible for:

1. Parsing the plan to extract tasks for the current process
2. Initializing thread managers, register managers, and other components
3. Distributing tasks to the appropriate threads
4. Setting up the execution environment

```mermaid
sequenceDiagram
    participant P as "Plan"
    participant R as "Runtime"
    participant TM as "ThreadManager"
    participant RM as "RegisterManager"
    participant T as "Thread"
    
    P->>R: Constructor(plan)
    Note over R: Initialize runtime components
    R->>RM: AddPlan(plan)
    R->>TM: AddThreads(thread_ids)
    
    loop For each task
        R->>R: Filter tasks for current machine
        R->>TM: GetThrd(task.thrd_id)
        TM->>T: Return thread
        R->>T: AddTask(task)
        R->>T: SendCmd(kConstructActor)
    end
    
    Note over R: Wait for actor construction to complete
    R->>T: SendCmd(kStart) to source tasks
```

Sources: [oneflow/core/job/runtime.cpp:62-116]

## Thread Management

The ThreadManager (`ThreadMgr`) is responsible for creating and managing execution threads. Each thread corresponds to a specific stream (a combination of device and execution context).

### Thread Creation and Management

```mermaid
classDiagram
    class ThreadMgr {
        -threads_ : HashMap<int64_t, Thread*>
        +AddThreads(thread_ids)
        +DeleteThreads(thread_ids)
        +GetThrd(thrd_id)
    }
    
    class Thread {
        -thrd_id_ : int64_t
        -actor_thread_ : std::thread
        -msg_channel_ : Channel<ActorMsg>
        -id2actor_ptr_ : HashMap<int64_t, Actor*>
        -stream_ctx_ : StreamContext*
        +AddTask(task)
        +GetMsgChannelPtr()
        +EnqueueActorMsg(msg)
        -PollMsgChannel()
        -ConstructActor(actor_id)
    }
    
    ThreadMgr "1" --> "*" Thread : manages
```

Sources: [oneflow/core/thread/thread_manager.h], [oneflow/core/thread/thread.h], [oneflow/core/thread/thread_manager.cpp]

When a plan is executed, the ThreadManager creates threads based on the stream IDs extracted from the plan. Each thread:

1. Has its own message channel for receiving actor commands and messages
2. Maintains a map from actor IDs to actor instances
3. Runs in its own physical thread (`actor_thread_`)
4. Continuously polls its message channel for new messages

Threads are responsible for constructing actors for the tasks assigned to them and processing messages for those actors.

```
// Thread lifecycle in OneFlow
1. Thread creation when Runtime calls ThreadMgr::AddThreads
2. Thread polls message channel continuously
3. When a kConstructActor message is received, Thread creates an actor
4. Thread processes messages for actors
5. Thread is terminated when Runtime destructor calls ThreadMgr::DeleteThreads
```

Sources: [oneflow/core/thread/thread.cpp:25-48], [oneflow/core/thread/thread_manager.cpp:21-37]

## Actor-Based Execution System

The core of OneFlow's execution model is its actor-based system, where each task is executed by an actor.

### Actor Creation and Lifecycle

When a thread receives a task, it creates an actor to execute that task:

```mermaid
sequenceDiagram
    participant T as "Thread"
    participant A as "Actor"
    participant K as "Kernel"
    participant RD as "RegisterDesc"
    participant RM as "RegisterManager"
    
    T->>T: ConstructActor(actor_id)
    T->>A: Create Actor
    A->>K: Initialize Kernel
    A->>RD: Get Register Descriptors
    A->>RM: Get/Create Registers
    
    Note over T,A: Ready for execution
    
    T->>A: ProcessMsg(kStart)
    A->>A: Act()
    A->>K: Launch()
    
    Note over T,A: Actor continues processing messages
    
    T->>A: ProcessMsg(data)
    A->>A: HandleRegstMsg()
    A->>A: TryActivateActor()
```

Sources: [oneflow/core/thread/thread.cpp:98-120], [oneflow/core/lazy/actor/actor.cpp]

### Actor Types and Responsibilities

OneFlow has different types of actors for different task types:

1. **Compute Actors**: Execute compute kernels (like convolution, matrix multiplication)
2. **Copy Actors**: Handle memory copies between devices
3. **Boxing Actors**: Handle data redistribution operations
4. **Control Actors**: Manage control flow

For efficiency, OneFlow also has a **LightActor** implementation that reduces overhead for simple tasks.

Sources: [oneflow/core/lazy/actor/actor.cpp], [oneflow/core/lazy/actor/light_actor.cpp]

### Actor Communication

Actors communicate through message passing, coordinated by the `ActorMsgBus`:

```mermaid
flowchart LR
    subgraph "Thread 1"
        A1["Actor A"] 
        A2["Actor B"]
    end
    
    subgraph "Thread 2"
        A3["Actor C"]
        A4["Actor D"]
    end
    
    AMB["ActorMsgBus"]
    
    A1 <--> AMB
    A2 <--> AMB
    A3 <--> AMB
    A4 <--> AMB
    
    A1 ---> A2
    A2 ---> A3
    A3 ---> A4
```

Sources: [oneflow/core/lazy/actor/actor_message.h], [oneflow/core/lazy/actor/actor_message_bus.cpp]

Messages can be:
- Command messages (e.g., start, stop)
- Register messages (data availability notifications)
- Custom messages for specific actor types

## Memory Management in Execution

OneFlow uses a register-based memory model where data is passed between operators through registers.

### Register Management

```mermaid
classDiagram
    class RegstMgr {
        -regst_desc_id2producer_task_id_
        -task_id2produced_regst_desc_
        -regst_desc_id2regst_
        +GetProducedRegst(actor_id, regst_name)
        +GetConsumedRegst(actor_id, regst_name)
    }
    
    class Regst {
        -regst_desc_
        -blob_map_
        +GetBlobByLbi(lbi)
        +GetSoleBlobByLbn(lbn)
    }
    
    class Blob {
        -data_ptr_
        -shape_
        -data_type_
        +mut_dptr()
        +dptr()
    }
    
    RegstMgr "1" --> "*" Regst : manages
    Regst "1" --> "*" Blob : contains
```

Sources: [oneflow/core/register/register_manager.h], [oneflow/core/kernel/kernel_util.h]

The execution model uses:
1. **Register Descriptors**: Define the structure and properties of registers
2. **Registers**: Actual runtime objects that hold data (blobs)
3. **Blobs**: Contiguous memory areas holding tensor data

### Memory Allocation Strategies

OneFlow supports several memory allocation strategies to optimize memory usage:

1. **Memory Size First Algorithm**: Prioritizes allocating memory by size
2. **Lifetime First Algorithm**: Prioritizes memory sharing based on object lifetimes
3. **Timeline Algorithm**: Uses operation schedules to optimize memory usage
4. **Memory Volume First Algorithm**: Allocates memory based on volume (size × lifetime)

These strategies are used to share memory between different registers to reduce peak memory usage.

Sources: [oneflow/core/job/intra_job_mem_sharing_util.cpp:35-40], [oneflow/core/job/intra_job_mem_sharing_util.cpp:338-387]

## Task Scheduling and Execution

The execution order of tasks is critical for both correctness and performance. OneFlow uses several techniques to optimize the execution schedule.

### Execution Order Determination

Tasks are organized in a dependency graph based on their producer-consumer relationships. The execution order follows these dependencies to ensure correctness.

```mermaid
flowchart TD
    T1["Task 1 (Source)"] --> T2["Task 2 (Compute)"]
    T1 --> T3["Task 3 (Compute)"]
    T2 --> T4["Task 4 (Compute)"]
    T3 --> T5["Task 5 (Compute)"]
    T4 --> T6["Task 6 (Sink)"]
    T5 --> T6
```

Sources: [oneflow/core/graph/task_graph.h]

### Straighten Algorithm for Optimizing Execution

OneFlow's "straighten algorithm" optimizes the execution order to:
1. **Maximize throughput**: By ordering operations to minimize idle time
2. **Minimize memory usage**: By scheduling operations to reduce peak memory
3. **Overlap computation and communication**: By interleaving CPU and GPU operations

```mermaid
flowchart TD
    subgraph "Before Straightening"
        B1["GPU Op 1"] --> B2["GPU Op 2"]
        B2 --> B3["GPU Op 3"]
        B3 --> B4["GPU Op 4"]
        
        BC1["CPU Op 1"] --> BC2["CPU Op 2"]
        BC2 --> BC3["CPU Op 3"]
    end
    
    subgraph "After Straightening (Optimize CPU-GPU Overlap)"
        A1["GPU Op 1"] --> A2["CPU Op 1"]
        A2 --> A3["GPU Op 2"]
        A3 --> A4["CPU Op 2"]
        A4 --> A5["GPU Op 3"]
        A5 --> A6["CPU Op 3"]
        A6 --> A7["GPU Op 4"]
    end
```

Sources: [oneflow/core/graph/straighten_nodes.cpp], [oneflow/core/graph/straighten_nodes.h]

The straighten algorithm supports multiple modes:
- `kDisableStraighten`: Use the original topological order
- `kSpeedFirst` (Overlap4Transfer): Optimize for execution speed
- `kMemoryFirst` (CompressMemory): Optimize for memory efficiency
- `kOverlap4CpuGpu`: Overlap CPU and GPU operations
- `kDelayShortGpu`: Delay short GPU operations

Sources: [oneflow/core/job/job_conf.proto:214-221], [oneflow/python/oneflow/nn/graph/graph_config.py:295-342]

## Runtime Execution Flow

When executing a plan, OneFlow follows these steps:

```mermaid
sequenceDiagram
    participant R as "Runtime"
    participant TM as "ThreadManager"
    participant T as "Thread"
    participant A as "Actor"
    participant K as "Kernel"
    
    R->>TM: AddThreads(thread_ids)
    
    loop For each Task
        R->>T: AddTask(task)
        R->>T: SendCmd(kConstructActor)
    end
    
    Note over R: Wait for all actors to be constructed
    
    loop For source tasks
        R->>T: SendCmd(kStart)
    end
    
    loop Actor Execution
        T->>A: ProcessMsg(msg)
        A->>A: ProcessMsg()
        opt If all inputs ready
            A->>K: Launch()
            A->>A: SendRegstMsgToConsumers()
        end
    end
    
    Note over R: Wait for all tasks to complete
```

Sources: [oneflow/core/job/runtime.cpp:62-116], [oneflow/core/lazy/actor/actor.cpp]

### Runtime Shutdown

When execution completes, the Runtime:
1. Waits for all actors to finish executing
2. Synchronizes between processes
3. Releases threads and resources

Sources: [oneflow/core/job/runtime.cpp:117-127]

## Optimizations and Configuration

OneFlow provides several options to tune the execution model's behavior:

### Memory Optimization Options

| Option | Description | Configuration Method |
|--------|-------------|---------------------|
| Memory Allocation Algorithm | Choose the memory allocation strategy | `memory_allocation_algorithm_conf` in JobConfigProto |
| Memory Compact Insert | Control memory compaction | `memory_compact_insert_conf` in JobConfigProto |
| Enable Reuse Memory | Enable/disable memory reuse | `enable_reuse_mem` in JobConfigProto |
| Enable Inplace | Enable/disable inplace operations | `enable_inplace` in JobConfigProto |
| Compress Memory | Use aggressive memory optimization | `enable_compress_memory` in GraphConfig |

Sources: [oneflow/core/job/job_conf.proto:169-179], [oneflow/python/oneflow/nn/graph/graph_config.py:343-356]

### Execution Optimization Options

| Option | Description | Configuration Method |
|--------|-------------|---------------------|
| Straighten Algorithm | Control execution ordering | `straighten_algorithm_tag_in_task_graph` in JobConfigProto |
| Fuse Operations | Fuse operations to reduce overhead | `enable_fuse_model_update_ops`, `enable_fuse_add_to_output` in GraphConfig |
| NCCL Optimization | Optimize NCCL communications | `enable_use_compute_stream` |
| Actor Optimization | Enable light actor optimization | Environment variable `ONEFLOW_ACTOR_ENABLE_LIGHT_ACTOR` |

Sources: [oneflow/core/job/job_conf.proto:293], [oneflow/python/oneflow/nn/graph/graph_config.py:142-191]

## Integration with Other Systems

The execution model integrates with other OneFlow systems:

1. **Compilation Pipeline**: Receives compiled plans to execute
2. **Tensor System**: Accesses tensor data through registers
3. **Operator System**: Executes operator kernels
4. **nn.Graph**: Provides the user-facing API for graph execution

```mermaid
flowchart LR
    CP["Compilation Pipeline"] --> EM["Execution Model"]
    TS["Tensor System"] <--> EM
    OS["Operator System"] <--> EM
    NG["nn.Graph"] --> EM
    
    subgraph "Execution Model Components"
        Runtime["Runtime"]
        ThreadMgr["ThreadManager"]
        ActorSystem["Actor System"]
        MemoryMgmt["Memory Management"]
    end
    
    EM --> Runtime
    Runtime --> ThreadMgr
    ThreadMgr --> ActorSystem
    ActorSystem --> MemoryMgmt
```

Sources: [oneflow/core/job/oneflow.cpp], [oneflow/core/framework/nn_graph.cpp]

## Summary

OneFlow's execution model uses an actor-based approach to efficiently execute neural network operations. Key components include:

1. **Runtime**: Manages the overall execution process
2. **ThreadManager/Thread**: Distributes tasks to execution threads
3. **Actor System**: Executes tasks and manages data flow
4. **Memory Management**: Optimizes memory usage
5. **Scheduling Algorithms**: Optimize execution order

This actor-based design allows OneFlow to efficiently handle complex computation graphs and optimize for both performance and memory usage.

Sources: [oneflow/core/job/runtime.cpp], [oneflow/core/thread/thread_manager.cpp], [oneflow/core/lazy/actor/actor.cpp]

---

# Page: Tensor System

# Tensor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/oneflow.rst](docs/source/oneflow.rst)
- [docs/source/tensor.rst](docs/source/tensor.rst)
- [oneflow/api/python/dlpack/converter.cpp](oneflow/api/python/dlpack/converter.cpp)
- [oneflow/api/python/framework/device.cpp](oneflow/api/python/framework/device.cpp)
- [oneflow/api/python/framework/tensor.cpp](oneflow/api/python/framework/tensor.cpp)
- [oneflow/api/python/framework/tensor_functions.cpp](oneflow/api/python/framework/tensor_functions.cpp)
- [oneflow/api/python/functional/tensor_api.cpp](oneflow/api/python/functional/tensor_api.cpp)
- [oneflow/core/autograd/gradient_funcs/layer_norm.cpp](oneflow/core/autograd/gradient_funcs/layer_norm.cpp)
- [oneflow/core/eager/eager_blob_object.cpp](oneflow/core/eager/eager_blob_object.cpp)
- [oneflow/core/eager/eager_blob_object.h](oneflow/core/eager/eager_blob_object.h)
- [oneflow/core/eager/tensor_storage.cpp](oneflow/core/eager/tensor_storage.cpp)
- [oneflow/core/eager/tensor_storage.h](oneflow/core/eager/tensor_storage.h)
- [oneflow/core/framework/device.cpp](oneflow/core/framework/device.cpp)
- [oneflow/core/framework/device.h](oneflow/core/framework/device.h)
- [oneflow/core/framework/tensor.cpp](oneflow/core/framework/tensor.cpp)
- [oneflow/core/framework/tensor.h](oneflow/core/framework/tensor.h)
- [oneflow/core/framework/tensor_impl.cpp](oneflow/core/framework/tensor_impl.cpp)
- [oneflow/core/framework/tensor_impl.h](oneflow/core/framework/tensor_impl.h)
- [oneflow/core/framework/tensor_methods.cpp](oneflow/core/framework/tensor_methods.cpp)
- [oneflow/core/framework/tensor_methods.h](oneflow/core/framework/tensor_methods.h)
- [oneflow/core/framework/tensor_storage.cpp](oneflow/core/framework/tensor_storage.cpp)
- [oneflow/core/framework/tensor_storage.h](oneflow/core/framework/tensor_storage.h)
- [oneflow/core/functional/functional_api.yaml](oneflow/core/functional/functional_api.yaml)
- [oneflow/core/functional/impl/array_functor.cpp](oneflow/core/functional/impl/array_functor.cpp)
- [oneflow/core/functional/impl/math_functor.cpp](oneflow/core/functional/impl/math_functor.cpp)
- [oneflow/core/functional/impl/nn_functor.cpp](oneflow/core/functional/impl/nn_functor.cpp)
- [oneflow/core/functional/impl/nn_grad_functor.cpp](oneflow/core/functional/impl/nn_grad_functor.cpp)
- [oneflow/core/job_rewriter/auto_mixed_precision.cpp](oneflow/core/job_rewriter/auto_mixed_precision.cpp)
- [oneflow/core/job_rewriter/auto_mixed_precision_lists.cpp](oneflow/core/job_rewriter/auto_mixed_precision_lists.cpp)
- [oneflow/core/vm/release_tensor_instruction_policy.h](oneflow/core/vm/release_tensor_instruction_policy.h)
- [oneflow/ir/include/OneFlow/OneFlowUserOps.td](oneflow/ir/include/OneFlow/OneFlowUserOps.td)
- [oneflow/user/kernels/layer_norm_cpu_kernel.cpp](oneflow/user/kernels/layer_norm_cpu_kernel.cpp)
- [oneflow/user/ops/layer_norm_op.cpp](oneflow/user/ops/layer_norm_op.cpp)
- [python/oneflow/__init__.py](python/oneflow/__init__.py)
- [python/oneflow/framework/docstr/__init__.py](python/oneflow/framework/docstr/__init__.py)
- [python/oneflow/framework/docstr/math_ops.py](python/oneflow/framework/docstr/math_ops.py)
- [python/oneflow/framework/docstr/tensor.py](python/oneflow/framework/docstr/tensor.py)
- [python/oneflow/framework/tensor.py](python/oneflow/framework/tensor.py)
- [python/oneflow/test/modules/test_from_numpy.py](python/oneflow/test/modules/test_from_numpy.py)

</details>



## Purpose and Scope

The Tensor System is the foundation of the OneFlow deep learning framework, providing the core data structure for storing and manipulating numerical data. This document covers the architecture and implementation of the tensor system, including tensor types, memory management, and how tensors integrate with other components of OneFlow. For information about tensor operations, see [Tensor API](#3.1), and for details about the internal implementation, see [Tensor Implementation](#3.2).

## Overview

In OneFlow, tensors are multi-dimensional arrays that support various data types and can reside on different devices (CPU or GPU). OneFlow's tensor system has several distinctive features:

- Support for both **local tensors** (similar to PyTorch tensors) and **global tensors** (which can be distributed across multiple devices)
- Integration with automatic differentiation for gradient computation
- Efficient memory management with support for different device types
- Lazy and eager execution modes

```mermaid
graph TD
    subgraph "User Interface"
        PythonAPI["Python API"]
        TensorOps["Tensor Operations"]
    end
    
    subgraph "Core Systems"
        Tensors["Tensor System"]
        Operators["Operator System"]
        Autograd["Autograd System"]
        Kernels["Kernel System"]
    end
    
    subgraph "Infrastructure"
        MemoryMgmt["Memory Management"]
        Device["Device Management"]
    end
    
    PythonAPI --> Tensors
    TensorOps --> Tensors
    TensorOps --> Operators
    
    Tensors --> Autograd
    Tensors --> Operators
    Operators --> Kernels
    
    Tensors --> MemoryMgmt
    Tensors --> Device
```

Sources: [oneflow/core/framework/tensor.h](), [python/oneflow/framework/tensor.py](), [docs/source/tensor.rst]()

## Tensor Architecture

The tensor system in OneFlow follows a layered architecture with clear separation between interface and implementation.

### Class Hierarchy

```mermaid
classDiagram
    class Tensor {
        +shape(): Shape
        +dtype(): DType
        +device(): Device
        +is_global(): bool
        +is_lazy(): bool
        +requires_grad(): bool
        +is_leaf(): bool
        +acc_grad(): Tensor
    }
    
    class TensorImpl {
        -autograd_meta_: AutogradMeta
        +shape(): Shape
        +dtype(): DType
        +is_global(): bool
        +is_lazy(): bool
        +requires_grad(): bool
    }
    
    class LocalTensorImpl {
        +device(): Device
        +stride(): Stride
        +tensor_storage(): TensorStorage
    }
    
    class GlobalTensorImpl {
        +parallel_desc(): ParallelDesc
        +nd_sbp(): NdSbp
        +cur_rank_phy_tensor(): LocalTensor
    }
    
    class EagerLocalTensorImpl {
        +eager_blob_object(): EagerBlobObject
    }
    
    class EagerGlobalTensorImpl {
        +consumer_nd_sbp_constraint(): NdSbp
    }
    
    class TensorStorage {
        +data_ptr(): void*
        +size(): size_t
        +device(): Device
    }
    
    class AutogradMeta {
        -requires_grad_: bool
        -is_leaf_: bool
        -grad_fn_node_: FunctionNode
        -acc_grad_: Tensor
    }
    
    Tensor --> TensorImpl: contains
    TensorImpl <|-- LocalTensorImpl: inherits
    TensorImpl <|-- GlobalTensorImpl: inherits
    LocalTensorImpl <|-- EagerLocalTensorImpl: inherits
    GlobalTensorImpl <|-- EagerGlobalTensorImpl: inherits
    TensorImpl --> AutogradMeta: contains
    LocalTensorImpl --> TensorStorage: references
```

Sources: [oneflow/core/framework/tensor.h:43-304](), [oneflow/core/framework/tensor_impl.h:103-293]()

### Key Components

1. **Tensor**: The main interface class that users interact with. It provides methods to access tensor properties and perform operations.

2. **TensorImpl**: The base implementation class that contains common functionality for all tensor types.

3. **LocalTensorImpl/GlobalTensorImpl**: Specialized implementations for local and global tensors.

4. **EagerLocalTensorImpl/EagerGlobalTensorImpl**: Implementations for tensors that are executed immediately.

5. **TensorStorage**: Manages the actual memory buffer where tensor data is stored.

6. **AutogradMeta**: Stores autograd-related information, such as whether the tensor requires gradients.

Sources: [oneflow/core/framework/tensor_impl.h](), [oneflow/core/framework/tensor_impl.cpp]()

## Tensor Types

OneFlow supports several tensor types to accommodate different usage scenarios:

### Local vs. Global Tensors

- **Local Tensors**: Reside on a single device and are similar to tensors in other frameworks like PyTorch
- **Global Tensors**: Can be distributed across multiple devices, supporting parallelized training

### Eager vs. Lazy Tensors

- **Eager Tensors**: Operations are executed immediately (default mode)
- **Lazy Tensors**: Operations are recorded and executed later, often used with the static graph feature

### Python Interface

In the Python interface, all these tensor types are represented by the same `oneflow.Tensor` class, which internally manages the different implementations.

```python
# Create a local tensor
local_tensor = flow.tensor([1, 2, 3], device="cuda:0")

# Create a global tensor
placement = flow.placement("cuda", ranks=[0, 1])
sbp = flow.sbp.broadcast
global_tensor = flow.tensor([1, 2, 3], placement=placement, sbp=sbp)
```

Sources: [python/oneflow/framework/tensor.py:24-151](), [oneflow/api/python/framework/tensor.cpp:56-105]()

## Memory Management

Tensor memory in OneFlow is managed through the `TensorStorage` component, which handles allocation, deallocation, and data transfer between devices.

### Memory Layout

```mermaid
graph TD
    subgraph "Tensor"
        TensorObject["Tensor Object"]
        MetaData["Metadata (shape, dtype, stride)"]
    end
    
    subgraph "TensorStorage"
        DataPointer["Data Pointer"]
        Size["Size"]
        DeviceInfo["Device Info"]
    end
    
    subgraph "Device Memory"
        MemoryBlock["Memory Block"]
    end
    
    TensorObject --> MetaData
    TensorObject --> TensorStorage
    TensorStorage --> DataPointer
    TensorStorage --> Size
    TensorStorage --> DeviceInfo
    DataPointer --> MemoryBlock
```

The `TensorStorage` component abstracts the memory management details, allowing tensors to focus on providing a high-level interface for operations.

Sources: [oneflow/core/eager/tensor_storage.h](), [oneflow/core/eager/eager_blob_object.h]()

## Tensor Creation

OneFlow provides several ways to create tensors:

### From Python Data

```python
# From a list
tensor = flow.tensor([1, 2, 3])

# From a NumPy array
import numpy as np
numpy_array = np.array([1, 2, 3])
tensor = flow.from_numpy(numpy_array)
```

### Creation Functions

```python
# Create a tensor filled with zeros
zeros_tensor = flow.zeros(3, 4)

# Create a tensor filled with ones
ones_tensor = flow.ones(3, 4)

# Create a tensor with random values
random_tensor = flow.rand(3, 4)
```

Internally, these functions use the functional API which is implemented through functors like `ZerosLikeFunctor`, `OnesLikeFunctor`, and `EmptyFunctor`.

Sources: [oneflow/core/functional/impl/array_functor.cpp:282-393](), [python/oneflow/__init__.py:400-419]()

## Tensor Operations

OneFlow provides a comprehensive set of operations for tensors:

### Basic Operations

- Arithmetic: `add`, `sub`, `mul`, `div`
- Comparison: `eq`, `ne`, `lt`, `gt`
- Logical: `logical_and`, `logical_or`, `logical_not`
- Reduction: `sum`, `mean`, `max`, `min`

### Advanced Operations

- Matrix operations: `matmul`, `bmm`
- Neural network operations: `conv2d`, `linear`
- Shape manipulation: `reshape`, `view`, `transpose`

Operations can be performed using both method-style and functional-style APIs:

```python
# Method-style
result = tensor1.add(tensor2)

# Functional-style
result = flow.add(tensor1, tensor2)
```

Sources: [oneflow/core/functional/impl/math_functor.cpp:39-646](), [oneflow/core/functional/functional_api.yaml:1-500]()

## Integration with Other Systems

The tensor system integrates with several other components in OneFlow:

### Autograd System

Tensors can track operations for automatic differentiation:

```python
x = flow.tensor([1.0, 2.0], requires_grad=True)
y = x * 2
y.sum().backward()
print(x.grad)  # Shows the gradient of x
```

Internally, this is handled by the `AutogradMeta` component, which stores gradient information and connects to the `FunctionNode` in the autograd graph.

### Operator System

Tensors serve as inputs and outputs for the operator system. The operator system defines how operations are executed on tensors.

```mermaid
graph LR
    subgraph "User Code"
        TensorOperation["Tensor Operation (e.g., add)"]
    end
    
    subgraph "Functional Layer"
        Functor["Operation Functor (e.g., AddFunctor)"]
    end
    
    subgraph "Operator System"
        Operator["Operator"]
        OpExpr["OperatorExpression"]
    end
    
    subgraph "Kernel System"
        Kernel["Kernel"]
    end
    
    TensorOperation --> Functor
    Functor --> OpExpr
    OpExpr --> Operator
    Operator --> Kernel
    Kernel --> TensorStorage["Tensor Storage"]
```

Sources: [oneflow/core/functional/impl/binary_functor.cpp](), [oneflow/core/functional/impl/nn_functor.cpp]()

### Device Management

Tensors can be moved between devices:

```python
cpu_tensor = flow.tensor([1, 2, 3])
gpu_tensor = cpu_tensor.to("cuda:0")
```

This is handled by the device management system, which manages device-specific memory allocation and data transfer.

Sources: [oneflow/core/framework/device.h](), [oneflow/core/framework/device.cpp]()

## Conclusion

The Tensor System is the foundation of OneFlow, providing a flexible and efficient data structure for deep learning operations. Its architecture supports both local and global tensors, integrates with automatic differentiation, and provides a comprehensive set of operations for neural network computations.

Sources: [oneflow/core/framework/tensor.h](), [oneflow/core/framework/tensor_impl.h](), [python/oneflow/framework/tensor.py]()

---

# Page: Tensor API

# Tensor API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/nn.functional.rst](docs/source/nn.functional.rst)
- [docs/source/nn.rst](docs/source/nn.rst)
- [docs/source/oneflow.rst](docs/source/oneflow.rst)
- [docs/source/tensor.rst](docs/source/tensor.rst)
- [oneflow/api/python/framework/tensor_functions.cpp](oneflow/api/python/framework/tensor_functions.cpp)
- [oneflow/core/autograd/gradient_funcs/activation.cpp](oneflow/core/autograd/gradient_funcs/activation.cpp)
- [oneflow/core/autograd/gradient_funcs/layer_norm.cpp](oneflow/core/autograd/gradient_funcs/layer_norm.cpp)
- [oneflow/core/functional/functional_api.yaml](oneflow/core/functional/functional_api.yaml)
- [oneflow/core/functional/impl/activation_functor.cpp](oneflow/core/functional/impl/activation_functor.cpp)
- [oneflow/core/functional/impl/array_functor.cpp](oneflow/core/functional/impl/array_functor.cpp)
- [oneflow/core/functional/impl/math_functor.cpp](oneflow/core/functional/impl/math_functor.cpp)
- [oneflow/core/functional/impl/nn_functor.cpp](oneflow/core/functional/impl/nn_functor.cpp)
- [oneflow/core/functional/impl/nn_grad_functor.cpp](oneflow/core/functional/impl/nn_grad_functor.cpp)
- [oneflow/core/job_rewriter/auto_mixed_precision.cpp](oneflow/core/job_rewriter/auto_mixed_precision.cpp)
- [oneflow/core/job_rewriter/auto_mixed_precision_lists.cpp](oneflow/core/job_rewriter/auto_mixed_precision_lists.cpp)
- [oneflow/ir/include/OneFlow/OneFlowUserOps.td](oneflow/ir/include/OneFlow/OneFlowUserOps.td)
- [oneflow/user/kernels/activation_kernels.cpp](oneflow/user/kernels/activation_kernels.cpp)
- [oneflow/user/kernels/layer_norm_cpu_kernel.cpp](oneflow/user/kernels/layer_norm_cpu_kernel.cpp)
- [oneflow/user/ops/layer_norm_op.cpp](oneflow/user/ops/layer_norm_op.cpp)
- [python/oneflow/__init__.py](python/oneflow/__init__.py)
- [python/oneflow/framework/docstr/__init__.py](python/oneflow/framework/docstr/__init__.py)
- [python/oneflow/framework/docstr/activation.py](python/oneflow/framework/docstr/activation.py)
- [python/oneflow/framework/docstr/distance.py](python/oneflow/framework/docstr/distance.py)
- [python/oneflow/framework/docstr/loss.py](python/oneflow/framework/docstr/loss.py)
- [python/oneflow/framework/docstr/math_ops.py](python/oneflow/framework/docstr/math_ops.py)
- [python/oneflow/framework/docstr/tensor.py](python/oneflow/framework/docstr/tensor.py)
- [python/oneflow/framework/tensor.py](python/oneflow/framework/tensor.py)
- [python/oneflow/nn/__init__.py](python/oneflow/nn/__init__.py)
- [python/oneflow/nn/functional/__init__.py](python/oneflow/nn/functional/__init__.py)
- [python/oneflow/nn/modules/activation.py](python/oneflow/nn/modules/activation.py)
- [python/oneflow/nn/modules/distance.py](python/oneflow/nn/modules/distance.py)
- [python/oneflow/nn/modules/instancenorm.py](python/oneflow/nn/modules/instancenorm.py)
- [python/oneflow/nn/modules/loss.py](python/oneflow/nn/modules/loss.py)
- [python/oneflow/nn/modules/norm.py](python/oneflow/nn/modules/norm.py)
- [python/oneflow/nn/modules/normalization.py](python/oneflow/nn/modules/normalization.py)
- [python/oneflow/test/exceptions/test_cosine_similarity.py](python/oneflow/test/exceptions/test_cosine_similarity.py)
- [python/oneflow/test/modules/test_activation.py](python/oneflow/test/modules/test_activation.py)
- [python/oneflow/test/modules/test_cosine_similarity.py](python/oneflow/test/modules/test_cosine_similarity.py)
- [python/oneflow/test/modules/test_loss.py](python/oneflow/test/modules/test_loss.py)
- [python/oneflow/test/modules/test_norm.py](python/oneflow/test/modules/test_norm.py)
- [python/oneflow/test/modules/test_pairwise_distance.py](python/oneflow/test/modules/test_pairwise_distance.py)

</details>



The Tensor API is the core interface for interacting with tensor objects in OneFlow. It defines the operations that can be performed on tensors, which are the fundamental data structures for deep learning computations. This document explains the design and usage of the Tensor API, including tensor creation, tensor operations, and implementation details.

For information about the internal implementation of tensors, see [Tensor Implementation](#3.2).
For information about the automatic differentiation system, see [Autograd System](#3.3).

## Tensor API Overview

The Tensor API in OneFlow provides a comprehensive set of operations for creating, manipulating, and computing with tensors. It serves as the foundation for building and executing neural networks and other machine learning models.

```mermaid
graph TD
    User["User Code"] --> PythonLayer["Python Layer"]
    PythonLayer --> TensorAPI["Tensor API"]
    TensorAPI --> Functors["C++ Functors"]
    Functors --> OpExpr["OpExpr"]
    OpExpr --> OpInterp["OpInterpUtil::Dispatch"]
    OpInterp --> Kernel["Kernel Execution"]
```

Sources: [oneflow/core/functional/functional_api.yaml:1-1400](), [python/oneflow/__init__.py:99-278]()

## Tensor Class and Structure

In OneFlow, tensors are represented by the `Tensor` class, which is exposed to users through Python. The Python `Tensor` object wraps a C++ `Tensor` object, which contains a `TensorImpl` that can be either a `LocalTensorImpl` for tensors on a single device or a `GlobalTensorImpl` for distributed tensors.

```mermaid
graph TD
    subgraph PythonTensor["Python Tensor Interface"]
        PyTensorObject["PyTensorObject"]
        TensorAttributes["shape, dtype, device"]
        TensorMethods["_add, _sub, _mul, _div"]
    end
    
    subgraph CppTensor["C++ Tensor Implementation"]
        TensorClass["Tensor"]
        TensorImpl["TensorImpl"]
        LocalTensorImpl["LocalTensorImpl"]
        GlobalTensorImpl["GlobalTensorImpl"]
        TensorStorage["TensorStorage"]
    end
    
    PyTensorObject --> TensorClass
    TensorClass --> TensorImpl
    TensorImpl --> LocalTensorImpl
    TensorImpl --> GlobalTensorImpl
    LocalTensorImpl --> TensorStorage
    GlobalTensorImpl --> TensorStorage
```

Sources: [python/oneflow/framework/tensor.py:24-486](), [oneflow/core/framework/tensor_util.h]()

## Tensor Creation

OneFlow provides multiple ways to create tensors:

1. Using the `tensor()` function to create a tensor from data:
   ```python
   x = flow.tensor([1, 2, 3])
   ```

2. Using factory functions like `empty()`, `zeros()`, or `ones()`:
   ```python
   x = flow.empty((2, 3))
   y = flow.zeros((2, 3))
   z = flow.ones((2, 3))
   ```

3. Using functions like `arange()` or `linspace()` to create tensors with specific patterns:
   ```python
   x = flow.arange(10)
   y = flow.linspace(0, 1, 10)
   ```

Sources: [python/oneflow/__init__.py:391-419](), [docs/source/oneflow.rst:61-82]()

## Tensor Operations

The Tensor API provides a rich set of operations categorized as follows:

```mermaid
graph TD
    TensorAPI["Tensor API"] --> Creation["Creation Ops"]
    TensorAPI --> Arithmetic["Arithmetic Ops"]
    TensorAPI --> Reduction["Reduction Ops"]
    TensorAPI --> Comparison["Comparison Ops"]
    TensorAPI --> Indexing["Indexing Ops"]
    TensorAPI --> Shape["Shape Ops"]
    TensorAPI --> Math["Math Ops"]
    TensorAPI --> NN["Neural Network Ops"]
    
    Creation --> tensor["tensor()"]
    Creation --> empty["empty()"]
    Creation --> zeros["zeros()"]
    Creation --> ones["ones()"]
    
    Arithmetic --> add["add()"]
    Arithmetic --> sub["sub()"]
    Arithmetic --> mul["mul()"]
    Arithmetic --> div["div()"]
    
    Reduction --> sum["sum()"]
    Reduction --> mean["mean()"]
    Reduction --> max["max()"]
    Reduction --> min["min()"]
    
    Comparison --> eq["eq()"]
    Comparison --> ne["ne()"]
    Comparison --> gt["gt()"]
    Comparison --> lt["lt()"]
    
    Indexing --> index_select["index_select()"]
    Indexing --> gather["gather()"]
    Indexing --> masked_select["masked_select()"]
    
    Shape --> reshape["reshape()"]
    Shape --> view["view()"]
    Shape --> transpose["transpose()"]
    Shape --> permute["permute()"]
    
    Math --> sin["sin()"]
    Math --> cos["cos()"]
    Math --> exp["exp()"]
    Math --> log["log()"]
    
    NN --> relu["relu()"]
    NN --> sigmoid["sigmoid()"]
    NN --> conv2d["conv2d()"]
    NN --> max_pool2d["max_pool2d()"]
```

Sources: [oneflow/core/functional/functional_api.yaml:23-1131](), [python/oneflow/__init__.py:99-278](), [docs/source/oneflow.rst:226-434]()

### Arithmetic Operations

Arithmetic operations include addition, subtraction, multiplication, and division. They can be performed between tensors or between a tensor and a scalar.

```python
# Element-wise addition
z = x + y  # Same as flow.add(x, y)

# Element-wise multiplication
z = x * y  # Same as flow.mul(x, y)

# Scalar multiplication
z = x * 5  # Same as flow.mul(x, 5)

# Matrix multiplication
z = flow.matmul(x, y)
```

These operations are implemented in C++ functors like `AddFunctor`, `MulFunctor`, etc.

Sources: [oneflow/core/functional/impl/math_functor.cpp:97-203](), [python/oneflow/framework/docstr/math_ops.py:40-83]()

### Reduction Operations

Reduction operations reduce a tensor along specified dimensions, resulting in a tensor with fewer dimensions.

```python
# Sum all elements
total = flow.sum(x)

# Mean along a dimension
mean_values = flow.mean(x, dim=0)

# Maximum value
max_value = flow.max(x)
```

Sources: [oneflow/core/functional/functional_api.yaml:382-433](), [python/oneflow/framework/docstr/math_ops.py:1080-1124]()

### Indexing and Slicing

OneFlow tensors support Python-style indexing and slicing:

```python
# Get a single element
value = x[0, 1]

# Get a slice
slice_tensor = x[0:2, 1:3]

# Advanced indexing
indices = flow.tensor([0, 2])
selected = flow.index_select(x, dim=0, index=indices)
```

Sources: [python/oneflow/framework/tensor.py:76-84](), [docs/source/tensor.rst:72-84]()

### Shape Operations

Shape operations transform the shape of a tensor without changing its data.

```python
# Reshape a tensor
y = flow.reshape(x, (3, 4))

# Transpose a tensor
y = flow.transpose(x, 0, 1)

# Squeeze dimensions of size 1
y = flow.squeeze(x)

# Unsqueeze (add a dimension of size 1)
y = flow.unsqueeze(x, dim=0)
```

Sources: [oneflow/core/functional/functional_api.yaml:484-523](), [docs/source/oneflow.rst:83-136]()

## Implementation Details

The Tensor API is implemented through a combination of Python and C++ code, with operations defined in YAML files and implemented as functors in C++.

```mermaid
graph TD
    YAMLDef["functional_api.yaml"] --> Generator["Code Generator"]
    Generator --> CPPImpl["C++ Implementation"]
    Generator --> PythonBinding["Python Binding"]
    
    subgraph Implementation
        CPPImpl --> MathFunctors["Math Functors"]
        CPPImpl --> ArrayFunctors["Array Functors"]
        CPPImpl --> NNFunctors["NN Functors"]
        
        MathFunctors --> AddFunctor["AddFunctor"]
        MathFunctors --> ScalarAddFunctor["ScalarAddFunctor"]
        
        ArrayFunctors --> ConcatFunctor["ConcatFunctor"]
        ArrayFunctors --> TransposeFunctor["TransposeFunctor"]
        
        NNFunctors --> ConvFunctor["ConvFunctor"]
        NNFunctors --> PoolFunctor["PoolFunctor"]
    end
    
    subgraph API
        PythonBinding --> TensorMethods["Tensor Methods"]
        PythonBinding --> FunctionalAPI["Functional API"]
        
        TensorMethods --> add_method["tensor._add()"]
        FunctionalAPI --> add_func["oneflow.add()"]
    end
    
    UserCode["User Code"] --> API
    API --> Implementation
    Implementation --> Kernel["Kernel Execution"]
```

Sources: [oneflow/core/functional/functional_api.yaml:1-1400](), [oneflow/core/functional/impl/math_functor.cpp:1-646](), [oneflow/core/functional/impl/array_functor.cpp:1-394](), [oneflow/core/functional/impl/nn_functor.cpp:1-167]()

### Operation Definition

Tensor operations are defined in YAML files that specify the operation's signature, inputs, outputs, and default values for parameters. For example, the definition for the `add` operation looks like:

```yaml
- name: "add"
  signature:
    [
      "Tensor (Tensor input, Tensor other, *, Scalar alpha=1, Bool inplace=False) => Add",
      "Tensor (Tensor input, Scalar other, *, Scalar alpha=1, Bool inplace=False) => ScalarAdd",
      "Tensor (Scalar input, Tensor other, *, Scalar alpha=1) => ScalarAdd",
      "Tensor (TensorTuple inputs, *, Bool inplace=False) => Add",
    ]
  bind_python: true
```

Sources: [oneflow/core/functional/functional_api.yaml:23-31]()

### C++ Implementation

Operations are implemented in C++ as functors. Each functor class overloads the `operator()` method to implement the operation. For example, the `ScalarAddFunctor` implements the addition of a scalar to a tensor:

```cpp
class ScalarAddFunctor : public ScalarMathBaseFunctor {
 public:
  ScalarAddFunctor() : ScalarMathBaseFunctor(/*op_name=*/"scalar_add") {}

  Maybe<Tensor> operator()(const std::shared_ptr<one::Tensor>& input, const Scalar& other,
                         const Scalar& alpha, const bool& inplace) const {
    // Implementation details...
  }
};
```

Sources: [oneflow/core/functional/impl/math_functor.cpp:132-151]()

### Python Binding

C++ functors are exposed to Python through bindings. This allows Python code to call the C++ implementations. The Python API provides two interfaces:

1. **Functional API**: Functions like `flow.add()` which operate on tensors as arguments.
2. **Method API**: Methods like `tensor._add()` which operate on the tensor object itself.

Sources: [python/oneflow/__init__.py:99-278](), [python/oneflow/framework/tensor.py:113-127](), [oneflow/api/python/framework/tensor_functions.cpp:96-108]()

## Special Tensor Types

### Global Tensors

OneFlow supports distributed computing through global tensors, which are tensors distributed across multiple devices or nodes. Global tensors have a `placement` attribute specifying where the tensor is located and an `sbp` attribute specifying how the tensor is distributed.

```python
# Create a global tensor
x = flow.tensor([1, 2, 3], placement=flow.placement("cuda", ranks=[0, 1]), sbp=flow.sbp.broadcast)
```

Sources: [python/oneflow/framework/tensor.py:289-297](), [python/oneflow/framework/tensor.py:433-452]()

### Lazy Tensors

OneFlow supports lazy evaluation through lazy tensors, which are tensors whose operations are deferred until they are needed. Lazy tensors are used in the `nn.Graph` feature for static graph execution.

```python
# Enable lazy mode
with flow.nn.graph.GraphContext():
    x = flow.tensor([1, 2, 3])  # Creates a lazy tensor
    y = x + 1  # Operation is deferred
```

Sources: [python/oneflow/framework/tensor.py:32-44](), [python/oneflow/__init__.py:34]()

## Conclusion

The Tensor API is the foundation of OneFlow's deep learning capabilities. It provides a comprehensive set of operations for creating, manipulating, and computing with tensors, enabling users to build and train complex neural networks. The API is designed to be intuitive and familiar to users of other deep learning frameworks, while leveraging OneFlow's unique capabilities for distributed training.

---

# Page: Tensor Implementation

# Tensor Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oneflow/api/python/dlpack/converter.cpp](oneflow/api/python/dlpack/converter.cpp)
- [oneflow/api/python/framework/device.cpp](oneflow/api/python/framework/device.cpp)
- [oneflow/api/python/framework/tensor.cpp](oneflow/api/python/framework/tensor.cpp)
- [oneflow/api/python/functional/tensor_api.cpp](oneflow/api/python/functional/tensor_api.cpp)
- [oneflow/core/eager/eager_blob_object.cpp](oneflow/core/eager/eager_blob_object.cpp)
- [oneflow/core/eager/eager_blob_object.h](oneflow/core/eager/eager_blob_object.h)
- [oneflow/core/eager/tensor_storage.cpp](oneflow/core/eager/tensor_storage.cpp)
- [oneflow/core/eager/tensor_storage.h](oneflow/core/eager/tensor_storage.h)
- [oneflow/core/framework/device.cpp](oneflow/core/framework/device.cpp)
- [oneflow/core/framework/device.h](oneflow/core/framework/device.h)
- [oneflow/core/framework/tensor.cpp](oneflow/core/framework/tensor.cpp)
- [oneflow/core/framework/tensor.h](oneflow/core/framework/tensor.h)
- [oneflow/core/framework/tensor_impl.cpp](oneflow/core/framework/tensor_impl.cpp)
- [oneflow/core/framework/tensor_impl.h](oneflow/core/framework/tensor_impl.h)
- [oneflow/core/framework/tensor_methods.cpp](oneflow/core/framework/tensor_methods.cpp)
- [oneflow/core/framework/tensor_methods.h](oneflow/core/framework/tensor_methods.h)
- [oneflow/core/framework/tensor_storage.cpp](oneflow/core/framework/tensor_storage.cpp)
- [oneflow/core/framework/tensor_storage.h](oneflow/core/framework/tensor_storage.h)
- [oneflow/core/kernel/kernel_util.cpp](oneflow/core/kernel/kernel_util.cpp)
- [oneflow/core/kernel/kernel_util.h](oneflow/core/kernel/kernel_util.h)
- [oneflow/core/vm/release_tensor_instruction_policy.h](oneflow/core/vm/release_tensor_instruction_policy.h)
- [python/oneflow/test/modules/test_from_numpy.py](python/oneflow/test/modules/test_from_numpy.py)

</details>



This document describes the internal implementation of tensors in OneFlow, including the tensor class hierarchy, memory management, storage mechanisms, and how these components work together. Understanding the tensor implementation is essential for developers who want to contribute to OneFlow or build high-performance extensions.

For information about using tensors through the public API, see [Tensor API](#3.1).

## Tensor Class Hierarchy

OneFlow's tensor system is built on a layered architecture that separates the interface from the implementation details. This separation allows for multiple tensor types while maintaining a consistent API.

```mermaid
graph TD
    Tensor["Tensor (Abstract Base)"] --> LocalTensor["LocalTensor"]
    Tensor --> GlobalTensor["GlobalTensor"]
    Tensor --> ProxyTensor["ProxyTensor<T>"]
    ProxyTensor --> Parameter["Parameter"]

    TensorIf["TensorIf<T>"] --> LocalTensor
    TensorIf --> GlobalTensor
    
    TensorImpl["TensorImpl"] --> LocalTensorImpl["LocalTensorImpl"]
    TensorImpl --> GlobalTensorImpl["GlobalTensorImpl"]
    
    LocalTensorImpl --> LazyLocalTensorImpl["LazyLocalTensorImpl"]
    LocalTensorImpl --> EagerLocalTensorImpl["EagerLocalTensorImpl"]
    
    GlobalTensorImpl --> LazyGlobalTensorImpl["LazyGlobalTensorImpl"]
    GlobalTensorImpl --> EagerGlobalTensorImpl["EagerGlobalTensorImpl"]
    
    LocalTensor -- "uses" --> LocalTensorImpl
    GlobalTensor -- "uses" --> GlobalTensorImpl
```

The main classes in this hierarchy are:

- **Tensor**: The abstract base class defining the common interface for all tensor types.
- **LocalTensor**: Represents tensors that exist on a single device.
- **GlobalTensor**: Represents tensors distributed across multiple devices in a cluster.
- **Parameter**: A specialized tensor type used for model parameters, similar to PyTorch's Parameter class.

The implementation layer includes:

- **TensorImpl**: Base implementation class with common functionality.
- **LocalTensorImpl/GlobalTensorImpl**: Base implementations for local and global tensors.
- **EagerLocalTensorImpl/LazyLocalTensorImpl**: Specific implementations for eager and lazy execution modes.
- **EagerGlobalTensorImpl/LazyGlobalTensorImpl**: Implementations for distributed tensors in eager and lazy modes.

Sources: [oneflow/core/framework/tensor.h:43-160](), [oneflow/core/framework/tensor_impl.h:50-356]()

## Memory Management and Storage

Tensor data is managed through a multi-level storage system that handles memory allocation, sharing, and release.

```mermaid
graph TD
    Tensor["Tensor"] -- "uses" --> TensorImpl["TensorImpl"]
    TensorImpl -- "owns" --> TensorStorage["one::TensorStorage"]
    TensorStorage -- "wraps" --> VMTensorStorage["vm::TensorStorage"]
    VMTensorStorage -- "manages" --> Memory["Raw Memory"]
    
    EagerBlobObject["EagerBlobObject"] -- "accesses" --> VMTensorStorage
    
    subgraph "Storage Types"
    VMTensorStorage --> RegularStorage["Regular TensorStorage"]
    VMTensorStorage --> RematStorage["RematableTensorStorage"]
    end
```

### Storage Components

1. **one::TensorStorage**: A high-level wrapper providing a clean interface to tensor implementations and handling release hooks.

2. **vm::TensorStorage**: The core storage class that:
   - Manages the actual memory allocation and deallocation
   - Tracks memory ownership and size
   - Handles stream synchronization for device operations
   - Supports custom deletion hooks

3. **vm::RematableTensorStorage**: A specialized storage type supporting Dynamic Tensor Rematerialization (DTR), which can release memory and recompute data on demand.

### Memory Management Process

When a tensor is created, the following occurs:

1. A `vm::TensorStorage` is allocated based on the device type.
2. The storage is wrapped in a `one::TensorStorage` for higher-level management.
3. An `EagerBlobObject` is created to access the storage and provide tensor operations.
4. When the tensor is no longer needed, reference counting ensures proper release of resources.

Sources: [oneflow/core/framework/tensor_storage.h:34-55](), [oneflow/core/eager/tensor_storage.h:34-133](), [oneflow/core/eager/eager_blob_object.h:46-165]()

## EagerBlobObject: The Core Data Container

The `EagerBlobObject` class serves as the core data container for tensors in eager mode, bridging between high-level tensor operations and low-level memory management.

```mermaid
graph TD
    EagerLocalTensorImpl["EagerLocalTensorImpl"] -- "contains" --> EagerBlobObject["EagerBlobObject"]
    EagerBlobObject -- "implements" --> UserOpTensor["user_op::Tensor"]
    EagerBlobObject -- "implements" --> TensorDesc["user_op::TensorDesc"]
    EagerBlobObject -- "owns" --> TensorStorage["vm::TensorStorage"]
    EagerBlobObject -- "refers to" --> TensorMeta["LocalTensorMeta"]
    
    EagerBlobObject -- "tracks" --> Shape["Shape"]
    EagerBlobObject -- "tracks" --> Stride["Stride"]
    EagerBlobObject -- "tracks" --> StorageOffset["Storage Offset"]
    EagerBlobObject -- "tracks" --> Streams["Producer & Last Used Streams"]
```

### Key Features and Responsibilities

- **Memory Management**: Allocates and deallocates memory through `TensorStorage`
- **Metadata Tracking**: Maintains shape, stride, and data type information
- **View Support**: Manages storage offsets for tensor views
- **Stream Management**: Tracks producer and last-used device streams
- **Memory Optimization**: Supports features like memory pinning and rematerialization

The `EagerBlobObject` implements both `user_op::Tensor` and `user_op::TensorDesc` interfaces, allowing it to be used directly in operator kernels.

Sources: [oneflow/core/eager/eager_blob_object.h:46-165](), [oneflow/core/eager/eager_blob_object.cpp:28-151]()

## View Mechanism

The view mechanism allows creating new tensors that share the underlying storage with existing tensors but have different metadata (shape, stride, offset). This enables memory-efficient operations like reshaping and slicing.

```mermaid
graph TD
    OriginalTensor["Original Tensor"] -- "view operation" --> ViewTensor["View Tensor"]
    
    subgraph "Shared Components"
    OriginalTensor -- "owns" --> Storage["TensorStorage"]
    ViewTensor -- "shares" --> Storage
    end
    
    subgraph "Unique Metadata"
    ViewTensor -- "has" --> NewShape["Different Shape"]
    ViewTensor -- "has" --> NewStride["Different Stride"]
    ViewTensor -- "has" --> StorageOffset["Storage Offset"]
    end
```

### Creating Views

Views are primarily created through the `view::BasicView` function, which:

1. Creates a new tensor with the requested shape and stride
2. Points it to the same storage as the original tensor
3. Sets the appropriate storage offset
4. Registers the tensor-view relationship for autograd

### Key View Operations

- **Reshape**: Changes a tensor's shape while maintaining element count
- **Slice**: Extracts a portion of a tensor with new strides and offset
- **Unsqueeze/Squeeze**: Adds or removes dimensions of size 1
- **Transpose**: Permutes tensor dimensions by changing strides

### View Implementation Details

In the eager local tensor implementation, views are handled by:

1. Creating a new `EagerLocalTensorImpl` that shares the storage with the original tensor
2. Setting a different storage offset if necessary
3. Tracking the view relationship for proper memory management
4. Setting up autograd connections for backpropagation through views

Sources: [oneflow/core/framework/tensor_methods.cpp:82-119](), [oneflow/core/framework/tensor_methods.h:42-96]()

## Device Management

OneFlow tensors can reside on different devices (CPU, CUDA, etc.), and the device system manages where tensor data is stored and where operations are executed.

```mermaid
graph TD
    Tensor["Tensor"] -- "placed on" --> Device["Device"]
    
    Device -- "has" --> DeviceType["DeviceType (cpu/cuda)"]
    Device -- "has" --> DeviceId["Device ID"]
    Device -- "has" --> MemCase["Memory Case"]
    Device -- "has" --> Rematable["Rematable Flag"]
    
    LocalTensor["LocalTensor"] -- "uses" --> SingleDevice["Single Device"]
    GlobalTensor["GlobalTensor"] -- "uses" --> ParallelDesc["Parallel Description"]
    ParallelDesc -- "contains" --> MultipleDevices["Multiple Devices"]
```

### The Device Class

The `Device` class encapsulates:

- **type**: String identifier ("cpu", "cuda", etc.)
- **enum_type**: Corresponding DeviceType enum value
- **device_id**: Numeric device identifier
- **rematable**: Whether tensor data can be rematerialized
- **mem_case**: Memory characteristics for allocation

### Memory Transfer and Management

Memory transfers between devices are handled by:

1. **AutoMemcpy**: Intelligent memory copy function that selects the appropriate copy method
2. **SyncAutoMemcpy**: Synchronous version that waits for transfer completion
3. **Device-specific allocators**: Handle memory allocation on different device types

### Device Integration with Tensors

- Each tensor has a device property that determines where its data resides
- Memory is allocated using device-specific allocators
- Operations dispatch to device-specific kernels
- Cross-device operations trigger appropriate memory transfers

Sources: [oneflow/core/framework/device.h:37-76](), [oneflow/core/framework/device.cpp:42-174](), [oneflow/core/kernel/kernel_util.cpp:27-67]()

## Python Interface

The Python interface to OneFlow's tensor implementation is provided through the `PyTensorObject` class, which wraps C++ tensor objects and exposes them to Python.

```mermaid
graph TD
    User["Python User"] -- "creates/uses" --> PyTensorObject["PyTensorObject"]
    PyTensorObject -- "wraps" --> CppTensor["C++ Tensor"]
    PyTensorObject -- "exposes" --> PythonMethods["Python Methods"]
    
    PythonMethods --> Properties["shape, dtype, device"]
    PythonMethods --> ViewOps["reshape, slice, view"]
    PythonMethods --> MemoryOps["pin_memory, to"]
    PythonMethods --> AutogradOps["requires_grad, grad"]
    
    PyTensorObject -- "implements" --> PyProtocols["Python Protocols"]
    PyProtocols --> Sequence["Sequence Protocol"]
    PyProtocols --> Mapping["Mapping Protocol"]
    PyProtocols --> Number["Number Protocol"]
```

### PyTensorObject Implementation

The `PyTensorObject` class:

1. Contains a `shared_ptr<Tensor>` to the underlying C++ tensor
2. Implements Python object protocols (sequence, mapping, number)
3. Manages Python reference counting through a carefully designed ownership system
4. Provides methods mirroring PyTorch's tensor API for compatibility

### Key Python Integration Features

- **Zero-copy NumPy integration**: Convert between NumPy arrays and tensors without copying data
- **DLPack support**: Exchange tensors with other frameworks without copying
- **Python protocol implementations**: Support for Python's standard protocols for easy usage
- **GC integration**: Proper memory management with Python's garbage collector

The Python interface is designed to be familiar to users of other ML frameworks while leveraging OneFlow's unique features.

Sources: [oneflow/api/python/framework/tensor.cpp:45-889](), [oneflow/api/python/functional/tensor_api.cpp:282-409](), [python/oneflow/test/modules/test_from_numpy.py:29-71]()

## Memory Optimization Features

OneFlow implements several memory optimization techniques for efficient tensor management:

### Pinned Memory

Tensors can be pinned to use page-locked memory, which enables faster CPU-GPU transfers:

```python
pinned_tensor = tensor.pin_memory()
```

Internally, this allocates memory using special page-locked allocators that prevent the memory from being swapped out.

### Offloading

For working with large models, tensors can be temporarily offloaded from GPU memory to CPU:

```python
tensor.offload()  # Move to CPU, free GPU memory
# Later...
tensor.load()     # Move back to original device
```

The implementation:
1. Copies data to a CPU tensor
2. Releases GPU memory
3. Restores the data when needed again

### Dynamic Tensor Rematerialization (DTR)

`RematableTensorStorage` provides advanced memory optimization through rematerialization:

1. Tensors can be evicted from memory when not in use
2. When needed again, they are recomputed rather than stored
3. The system intelligently decides which tensors to evict based on recomputation cost

This allows fitting larger models into limited device memory by trading computation for storage.

Sources: [oneflow/core/framework/tensor.cpp:157-211](), [oneflow/core/vm/release_tensor_instruction_policy.h:41-192](), [oneflow/core/eager/tensor_storage.cpp:34-192]()

## Memory Copy and Management Utilities

OneFlow provides low-level utilities for memory management and data transfer between devices:

### AutoMemcpy System

The `AutoMemcpy` function automatically selects the appropriate memory copy method based on source and destination memory types:

```cpp
void AutoMemcpy(ep::Stream* stream, void* dst, const void* src, size_t sz,
                const MemoryCase& dst_mem_case, const MemoryCase& src_mem_case);
```

This function supports:
- Host-to-device transfers (CPU to GPU)
- Device-to-host transfers (GPU to CPU)
- Device-to-device transfers (GPU to GPU)
- Host-to-host transfers (CPU to CPU)

A synchronous version `SyncAutoMemcpy` is also available, which waits for the operation to complete.

### Memory Allocation Process

The memory allocation process for tensors involves:

1. Determining required memory size based on shape, data type, and strides
2. Requesting memory from the appropriate device allocator
3. Setting up release hooks to ensure proper cleanup
4. Registering with appropriate streams for execution synchronization

Memory is deallocated when:
- The tensor is explicitly freed
- Python garbage collection releases the PyTensorObject
- Reference counting indicates no more users of the storage

Sources: [oneflow/core/kernel/kernel_util.h:35-41](), [oneflow/core/kernel/kernel_util.cpp:27-67](), [oneflow/core/eager/eager_blob_object.cpp:96-132]()

## Conclusion

OneFlow's tensor implementation provides a robust foundation for deep learning computations. The system separates interfaces from implementations, supports both local and distributed tensors, and implements efficient memory management strategies.

Key features include:
- A flexible class hierarchy supporting different tensor types and execution modes
- Efficient memory management through a multi-level storage system
- View mechanism for memory-efficient tensor operations
- Comprehensive device management for multi-device execution
- Python integration with familiar APIs and zero-copy data exchange
- Advanced memory optimization features for working with large models

This implementation allows OneFlow to provide both ease of use and high performance for deep learning applications, from single-device training to distributed multi-device deployment.

---

# Page: Autograd System

# Autograd System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oneflow/api/python/autograd/autograd.cpp](oneflow/api/python/autograd/autograd.cpp)
- [oneflow/api/python/autograd/function_node.cpp](oneflow/api/python/autograd/function_node.cpp)
- [oneflow/api/python/framework/instructions_builder.cpp](oneflow/api/python/framework/instructions_builder.cpp)
- [oneflow/core/autograd/autograd_engine.cpp](oneflow/core/autograd/autograd_engine.cpp)
- [oneflow/core/autograd/autograd_engine.h](oneflow/core/autograd/autograd_engine.h)
- [oneflow/core/autograd/autograd_meta.cpp](oneflow/core/autograd/autograd_meta.cpp)
- [oneflow/core/autograd/autograd_meta.h](oneflow/core/autograd/autograd_meta.h)
- [oneflow/core/autograd/gradient_funcs/concat.cpp](oneflow/core/autograd/gradient_funcs/concat.cpp)
- [oneflow/core/common/shape.cpp](oneflow/core/common/shape.cpp)
- [oneflow/core/common/shape.h](oneflow/core/common/shape.h)
- [oneflow/core/framework/instructions_builder.cpp](oneflow/core/framework/instructions_builder.cpp)
- [oneflow/core/framework/instructions_builder.h](oneflow/core/framework/instructions_builder.h)
- [oneflow/core/framework/tensor_arg.cpp](oneflow/core/framework/tensor_arg.cpp)
- [oneflow/core/framework/tensor_arg.h](oneflow/core/framework/tensor_arg.h)
- [oneflow/core/job_rewriter/autograd.cpp](oneflow/core/job_rewriter/autograd.cpp)
- [oneflow/core/job_rewriter/autograd.h](oneflow/core/job_rewriter/autograd.h)
- [oneflow/core/job_rewriter/clip_by_global_norm_job_pass_state.h](oneflow/core/job_rewriter/clip_by_global_norm_job_pass_state.h)
- [oneflow/user/kernels/binary_concat_kernel.cu](oneflow/user/kernels/binary_concat_kernel.cu)
- [oneflow/user/kernels/concat_kernel.cpp](oneflow/user/kernels/concat_kernel.cpp)
- [oneflow/user/kernels/stack_kernel.cpp](oneflow/user/kernels/stack_kernel.cpp)
- [oneflow/user/ops/concat_op.cpp](oneflow/user/ops/concat_op.cpp)
- [oneflow/user/ops/stack_op.cpp](oneflow/user/ops/stack_op.cpp)
- [python/oneflow/autograd/autograd.py](python/oneflow/autograd/autograd.py)
- [python/oneflow/nn/functional/ctc_loss.py](python/oneflow/nn/functional/ctc_loss.py)
- [python/oneflow/nn/modules/_functions.py](python/oneflow/nn/modules/_functions.py)
- [python/oneflow/test/exceptions/test_autograd.py](python/oneflow/test/exceptions/test_autograd.py)
- [python/oneflow/test/modules/test_autograd.py](python/oneflow/test/modules/test_autograd.py)
- [python/oneflow/test/modules/test_concat.py](python/oneflow/test/modules/test_concat.py)
- [python/oneflow/test/modules/test_global_concat.py](python/oneflow/test/modules/test_global_concat.py)

</details>



The Autograd system in OneFlow is responsible for automatic differentiation, which is fundamental for training neural networks. It tracks operations performed on tensors, builds a computation graph, and computes gradients during the backward pass. This page describes the design, components, and workflow of the Autograd system.

## Overview

OneFlow's Autograd system enables gradient-based optimization by automatically computing derivatives of functions with respect to input tensors. It records operations as they happen and then replays them in reverse to compute gradients.

```mermaid
graph TD
    subgraph "Forward Pass"
        A["Tensor Operations"]
        B["Build Computation Graph"]
    end
    
    subgraph "Backward Pass"
        C["Trigger Backward"]
        D["Compute Dependencies"]
        E["Apply Backward Functions"]
        F["Accumulate Gradients"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    style A fill:#f8f8f8
    style B fill:#f8f8f8
    style C fill:#f8f8f8
    style D fill:#f8f8f8
    style E fill:#f8f8f8
    style F fill:#f8f8f8
```

Sources:
- [oneflow/core/autograd/autograd_engine.cpp:127-145](oneflow/core/autograd/autograd_engine.cpp)
- [oneflow/core/autograd/autograd_engine.cpp:456-470](oneflow/core/autograd/autograd_engine.cpp)
- [oneflow/core/autograd/autograd_engine.cpp:473-487](oneflow/core/autograd/autograd_engine.cpp)

## Core Components

The Autograd system is built around these primary components:

### Function Nodes

Function nodes represent operations in the computation graph and store references to the backward functions needed for gradient computation.

```mermaid
classDiagram
    class FunctionNode {
        +string name_
        +vector~tuple~shared_ptr~FunctionNode~, int~~ next_functions_
        +vector~shared_ptr~AutogradMeta~~ input_meta_data_
        +vector~shared_ptr~AutogradMeta~~ output_meta_data_
        +shared_ptr~BackwardFunction~ backward_fn_
        +Apply(bool create_graph) Maybe~bool~
        +AccGrad4LeafTensor(bool create_graph) Maybe~void~
        +ReleaseData() void
    }
    
    class GraphFunctionNode {
        +New(string name, shared_ptr~BackwardFunction~, TensorTuple inputs, TensorTuple outputs) shared_ptr~GraphFunctionNode~
        +ReleaseData() void
    }
    
    FunctionNode <|-- GraphFunctionNode
```

Sources:
- [oneflow/core/autograd/autograd_engine.h:45-96](oneflow/core/autograd/autograd_engine.h)
- [oneflow/core/autograd/autograd_engine.h:129-144](oneflow/core/autograd/autograd_engine.h)
- [oneflow/core/autograd/autograd_engine.cpp:183-233](oneflow/core/autograd/autograd_engine.cpp)

### Autograd Meta

`AutogradMeta` is attached to tensors and stores their gradient-related information.

```mermaid
classDiagram
    class AutogradMeta {
        -bool is_leaf_
        -bool requires_grad_
        -bool retain_grad_
        -shared_ptr~Tensor~ acc_grad_
        -shared_ptr~TensorArg~ current_grad_
        -vector~Hook~ hooks_
        -vector~Hook~ post_grad_accumulation_hooks_
        +requires_grad() bool
        +is_leaf() bool
        +acc_grad() shared_ptr~Tensor~
        +current_grad() shared_ptr~TensorArg~
        +current_grad_value() Maybe~Tensor~
        +set_acc_grad(shared_ptr~Tensor~) Maybe~void~
    }
    
    class TensorArg {
        -shared_ptr~Tensor~ acc_tensor_
        +Empty() bool
        +Release() void
        +PushPartialTensor(shared_ptr~Tensor~) Maybe~void~
        +GetAccTensor() Maybe~Tensor~
    }
    
    AutogradMeta --> TensorArg: contains
```

Sources:
- [oneflow/core/autograd/autograd_meta.h:41-84](oneflow/core/autograd/autograd_meta.h)
- [oneflow/core/framework/tensor_arg.h:32-45](oneflow/core/framework/tensor_arg.h)
- [oneflow/core/autograd/autograd_meta.cpp:64-101](oneflow/core/autograd/autograd_meta.cpp)
- [oneflow/core/framework/tensor_arg.cpp:24-48](oneflow/core/framework/tensor_arg.cpp)

### Graph Task

`GraphTask` manages the execution of the backward pass. It computes dependencies between nodes, prunes unnecessary nodes, and orchestrates the backward pass.

```mermaid
classDiagram
    class GraphTask {
        -bool retain_graph_
        -bool create_graph_
        -vector~FunctionNode*~ roots_
        -HashMap~FunctionNode*, ExecInfo~ grad_fn2exec_info_
        -shared_ptr~TensorTuple~ captured_grads_
        +ComputeDependencies() Maybe~void~
        +ComputeDependenciesAndPruneNode(TensorTuple inputs, bool allow_unused) Maybe~void~
        +Apply(bool save_grad_for_leaf) Maybe~void~
        +GetCapturedGrads() shared_ptr~TensorTuple~
    }
    
    class ExecInfo {
        +int32_t dependencies
        +bool need_execute
        +unique_ptr~vector~pair~size_t, size_t~~~ capture_indices
    }
    
    GraphTask --> ExecInfo: contains
```

Sources:
- [oneflow/core/autograd/autograd_engine.h:146-175](oneflow/core/autograd/autograd_engine.h)
- [oneflow/core/autograd/autograd_engine.cpp:272-426](oneflow/core/autograd/autograd_engine.cpp)
- [oneflow/core/autograd/autograd_engine.cpp:328-415](oneflow/core/autograd/autograd_engine.cpp)

### Autograd Engine

The `AutogradEngine` orchestrates automatic differentiation. The `GraphAutogradEngine` is the implementation used for eager execution.

```mermaid
classDiagram
    class AutogradEngine {
        +RunBackwardAndSaveGrads4LeafTensorIf(TensorTuple outputs, TensorTuple out_grads, bool retain_graph, bool create_graph) Maybe~void~
        +RunBackwardAndReturnInputsTensorGradIf(TensorTuple outputs, TensorTuple inputs, TensorTuple out_grads, bool retain_graph, bool create_graph, bool allow_unused) Maybe~TensorTuple~
        +ClearEngine() void
        +AddNode(string name, shared_ptr~BackwardFunction~, TensorTuple inputs, TensorTuple* outputs) Maybe~FunctionNode~
    }
    
    class GraphAutogradEngine {
        +ClearEngine() void
        +AddNode(string name, shared_ptr~BackwardFunction~, TensorTuple inputs, TensorTuple* outputs) Maybe~FunctionNode~
    }
    
    AutogradEngine <|-- GraphAutogradEngine
```

Sources:
- [oneflow/core/autograd/autograd_engine.h:98-126](oneflow/core/autograd/autograd_engine.h)
- [oneflow/core/autograd/autograd_engine.h:177-197](oneflow/core/autograd/autograd_engine.h)
- [oneflow/core/autograd/autograd_engine.cpp:127-147](oneflow/core/autograd/autograd_engine.cpp)
- [oneflow/core/autograd/autograd_engine.cpp:456-488](oneflow/core/autograd/autograd_engine.cpp)

## Computation Graph Building

During the forward pass, the Autograd system records operations by creating `FunctionNode` objects that represent the operations and their connections.

```mermaid
graph TD
    subgraph "Computation Graph Building"
        A["User Operation"] -->|"Creates"| B["FunctionNode"]
        B -->|"Stores"| C["Backward Function"]
        B -->|"Records"| D["Input Tensors"]
        B -->|"Records"| E["Output Tensors"]
        D -->|"Connects to"| F["Previous Nodes"]
        E -->|"Sets grad_fn to"| B
    end
    
    style A fill:#f8f8f8
    style B fill:#f8f8f8
    style C fill:#f8f8f8
    style D fill:#f8f8f8
    style E fill:#f8f8f8
    style F fill:#f8f8f8
```

When a tensor operation is performed, these key steps occur:

1. A new `GraphFunctionNode` is created to represent the operation
2. The node records references to input tensors and their autograd metadata
3. The node connects to previous nodes in the computation graph
4. The node stores the backward function needed for gradient computation
5. Output tensors receive a reference to this node as their `grad_fn`

Sources:
- [oneflow/core/autograd/autograd_engine.cpp:490-513](oneflow/core/autograd/autograd_engine.cpp)
- [oneflow/core/autograd/autograd_engine.cpp:238-270](oneflow/core/autograd/autograd_engine.cpp)

### Adding Nodes to the Graph

The `AddNode` method of `GraphAutogradEngine` handles the creation and connection of function nodes:

```cpp
Maybe<FunctionNode> GraphAutogradEngine::AddNode(
    const std::string& name, const std::shared_ptr<BackwardFunction>& backward_fn,
    const TensorTuple& inputs, TensorTuple* outputs) {
  // First add accumulate function nodes for leaf tensors that require gradients
  for (const std::shared_ptr<Tensor>& in_tensor : inputs) {
    if (in_tensor->is_leaf() && in_tensor->requires_grad()) {
      if (!in_tensor->grad_fn_node()) { JUST(AddAccumulateFunctionNode(in_tensor)); }
    }
  }

  // Create new function node for this operation
  std::shared_ptr<FunctionNode> func_node =
      GraphFunctionNode::New(name, backward_fn, inputs, *outputs);
  
  // Set the function node for all output tensors
  for (int i = 0; i < outputs->size(); ++i) {
    const std::shared_ptr<Tensor>& out_tensor = JUST(VectorAt(*outputs, i));
    out_tensor->set_grad_fn_node(func_node);
    out_tensor->set_grad_fn_output_index(i);
  }
  
  // Set scope for lazy mode
  if (LazyMode::is_enabled()) { func_node->set_scope(JUST(GetCurrentScope())); }
  
  return func_node;
}
```

Sources:
- [oneflow/core/autograd/autograd_engine.cpp:490-513](oneflow/core/autograd/autograd_engine.cpp)

## Backward Pass

The backward pass computes gradients by traversing the computation graph in reverse and applying the backward functions.

```mermaid
graph TD
    subgraph "Backward Pass Flow"
        A["Call backward/grad"] --> B["Create GraphTask"]
        B --> C["Compute Node Dependencies"]
        C --> D["Build Execution Queue"]
        D --> E["Apply Backward Functions"]
        E --> F["Accumulate Gradients"]
        F --> G["Release Resources if not retain_graph"]
    end
    
    style A fill:#f8f8f8
    style B fill:#f8f8f8
    style C fill:#f8f8f8
    style D fill:#f8f8f8
    style E fill:#f8f8f8
    style F fill:#f8f8f8
    style G fill:#f8f8f8
```

The backward pass follows these key steps:

1. **Initialization**: Create a `GraphTask` with the output tensors from which to start the backward pass
2. **Dependency Computation**: Count incoming edges for each node to determine execution order
3. **Pruning**: For `grad()` calls, prune nodes not needed for computing requested gradients
4. **Execution**: Process nodes in topological order (when all dependencies are resolved)
5. **Gradient Accumulation**: For leaf tensors or tensors with `retain_grad=True`, accumulate gradients

Sources:
- [oneflow/core/autograd/autograd_engine.cpp:456-470](oneflow/core/autograd/autograd_engine.cpp)
- [oneflow/core/autograd/autograd_engine.cpp:473-487](oneflow/core/autograd/autograd_engine.cpp)
- [oneflow/core/autograd/autograd_engine.cpp:328-415](oneflow/core/autograd/autograd_engine.cpp)
- [oneflow/core/autograd/autograd_engine.cpp:417-454](oneflow/core/autograd/autograd_engine.cpp)

### Computing Dependencies

The `ComputeDependencies` method in `GraphTask` analyzes the computation graph to determine execution order:

```cpp
Maybe<void> GraphTask::ComputeDependencies() {
  HashSet<FunctionNode*> seen;
  std::stack<FunctionNode*> stack;
  for (FunctionNode* node : roots_) {
    stack.push(node);
    grad_fn2exec_info_[node].need_execute = true;
  }

  while (!stack.empty()) {
    FunctionNode* node = stack.top();
    stack.pop();
    if (/*bool has_seen=*/!seen.insert(node).second) { continue; }
    for (const auto& next_grad_fn : node->next_functions()) {
      FunctionNode* next_node = std::get<0>(next_grad_fn).get();
      ExecInfo& exec_info = grad_fn2exec_info_[next_node];
      exec_info.dependencies += 1;
      exec_info.need_execute = true;
      if (seen.find(next_node) == seen.end()) { stack.push(next_node); }
    }
  }
  return Maybe<void>::Ok();
}
```

Sources:
- [oneflow/core/autograd/autograd_engine.cpp:328-350](oneflow/core/autograd/autograd_engine.cpp)

### Applying Backward Functions

The `Apply` method handles the execution of the backward pass:

```cpp
Maybe<void> GraphTask::Apply(bool save_grad_for_leaf) {
  std::queue<FunctionNode*> queue;
  for (FunctionNode* node : roots_) {
    if (grad_fn2exec_info_[node].dependencies == 0) { queue.push(node); }
  }

  while (!queue.empty()) {
    FunctionNode* node = queue.front();
    queue.pop();
    auto& exec_info = grad_fn2exec_info_[node];

    if (!exec_info.need_execute) {
      node->ReleaseOutTensorArgs();
      continue;
    }
    
    // Apply backward function to compute gradients
    if (/*bool not_ready_to_apply=*/!(JUST(node->Apply(create_graph_)))) { continue; }
    
    // Capture gradients for grad() calls
    if (exec_info.capture_indices) {
      for (const auto& out_idx_and_capture_idx : *exec_info.capture_indices) {
        JUST(VectorAt(*captured_grads_, out_idx_and_capture_idx.second)) =
            JUST(JUST(VectorAt(node->output_meta_data_, out_idx_and_capture_idx.first))
                   ->current_grad_value());
      }
    }
    
    // Accumulate gradients for leaf nodes
    if (save_grad_for_leaf) { JUST(node->AccGrad4LeafTensor(create_graph_)); }
    
    // Accumulate gradients for nodes with retain_grad=true
    JUST(node->AccGrad4RetainGradTensor(create_graph_));
    
    // Clean up resources
    node->ReleaseOutTensorArgs();
    if (!retain_graph_) { node->ReleaseData(); }

    // Update dependencies and schedule ready nodes
    for (const auto& next_grad_fn : node->next_functions()) {
      FunctionNode* next_node = std::get<0>(next_grad_fn).get();
      int32_t& dependencies = grad_fn2exec_info_[next_node].dependencies;
      dependencies -= 1;
      if (dependencies == 0) { queue.push(next_node); }
    }
  }
  return Maybe<void>::Ok();
}
```

Sources:
- [oneflow/core/autograd/autograd_engine.cpp:417-454](oneflow/core/autograd/autograd_engine.cpp)

## Gradient Accumulation

Gradients are accumulated in the `AutogradMeta` associated with tensors. For leaf tensors and tensors with `retain_grad=True`, gradients are stored in the `acc_grad` field.

```mermaid
graph TD
    subgraph "Gradient Accumulation Flow"
        A["FunctionNode::Apply"] --> B["Compute Gradients"]
        B --> C["Push Partial Tensor to current_grad"]
        C --> E{"Is Leaf or\nretain_grad=True?"}
        E -->|"Yes"| F["Copy current_grad to acc_grad"]
        F --> G["Apply Post Accumulation Hooks"]
    end
    
    style A fill:#f8f8f8
    style B fill:#f8f8f8
    style C fill:#f8f8f8
    style E fill:#f8f8f8
    style F fill:#f8f8f8
    style G fill:#f8f8f8
```

The gradient accumulation process includes:

1. Computing gradients via the backward function of a `FunctionNode`
2. Pushing the computed gradient to the `current_grad` TensorArg
3. For leaf tensors and tensors with `retain_grad=True`, copying from `current_grad` to `acc_grad`
4. Applying any post-accumulation hooks to the gradients

Sources:
- [oneflow/core/autograd/autograd_engine.cpp:149-177](oneflow/core/autograd/autograd_engine.cpp)
- [oneflow/core/autograd/autograd_engine.cpp:86-106](oneflow/core/autograd/autograd_engine.cpp)
- [oneflow/core/framework/tensor_arg.cpp:24-48](oneflow/core/framework/tensor_arg.cpp)

### CopyOrAccGrad Method

This method handles copying or accumulating gradients from `current_grad` to `acc_grad`:

```cpp
Maybe<void> CopyOrAccGrad(AutogradMeta* autograd_meta, bool autograd_mode) {
  autograd::AutoGradMode mode(autograd_mode);
  auto current_grad = JUST(autograd_meta->current_grad_value());
  if (!current_grad) { return Maybe<void>::Ok(); }
  if (autograd_meta->acc_grad()) {
    JUST(functional::Add(autograd_meta->acc_grad(), current_grad, /*alpha=*/1.0,
                         /*inplace=*/true));
  } else {
    // NOTE: acc_grad can not share data with current_grad, because accumulate acc_grad
    // with inplace operation and it maybe change current_grad to get wrong result.
    if (!LazyMode::is_enabled()) { current_grad = JUST(functional::Identity(current_grad)); }
    JUST(autograd_meta->set_acc_grad(current_grad));
  }
  for (const auto& hook : autograd_meta->post_grad_accumulation_hooks()) {
    auto new_grad = hook(autograd_meta->acc_grad());
    if (new_grad) { JUST(autograd_meta->set_acc_grad(new_grad)); }
  }

  return Maybe<void>::Ok();
}
```

Sources:
- [oneflow/core/autograd/autograd_engine.cpp:86-106](oneflow/core/autograd/autograd_engine.cpp)

## Python API

OneFlow's Autograd system provides a user-friendly Python API for computing gradients.

### Key Functions

| Function | Description | Key Parameters |
|----------|-------------|----------------|
| `backward()` | Computes the sum of gradients of outputs with respect to graph leaves | `tensors`: Tensors to compute gradients for<br>`grad_tensors`: Initial gradients<br>`retain_graph`: Whether to retain the computation graph<br>`create_graph`: Whether to create a graph for higher-order derivatives |
| `grad()` | Computes and returns gradients of outputs with respect to specified inputs | `outputs`: Output tensors<br>`inputs`: Input tensors for which to compute gradients<br>`grad_outputs`: Initial gradients<br>`retain_graph`: Whether to retain the computation graph<br>`create_graph`: Whether to create a graph for higher-order derivatives<br>`allow_unused`: Whether to allow inputs that don't affect outputs |

Sources:
- [oneflow/api/python/autograd/autograd.cpp:104-132](oneflow/api/python/autograd/autograd.cpp)
- [python/oneflow/autograd/autograd.py:25-127](python/oneflow/autograd/autograd.py)

### Usage Example

```python
# Create tensors with requires_grad=True
x = flow.tensor([1.0, 2.0, 3.0], requires_grad=True)
y = flow.tensor([4.0, 5.0, 6.0], requires_grad=True)

# Forward pass
z = x * y
loss = z.sum()

# Backward pass computes gradients for leaf tensors (x and y)
loss.backward()

# Access gradients
print(x.grad)  # y values: [4.0, 5.0, 6.0]
print(y.grad)  # x values: [1.0, 2.0, 3.0]

# Using grad() for more control
# Compute gradients of z with respect to x only
x_grad = flow.autograd.grad(z, x)
```

Sources:
- [python/oneflow/test/modules/test_autograd.py:28-77](python/oneflow/test/modules/test_autograd.py)
- [python/oneflow/autograd/autograd.py:25-127](python/oneflow/autograd/autograd.py)

## Integration with Other Systems

The Autograd system interacts with several other components in OneFlow:

```mermaid
graph TD
    subgraph "OneFlow Framework"
        A["Autograd System"] <-->|"Creates Ops"| B["Operator System"]
        A <-->|"Uses"| C["Tensor System"]
        A -->|"Triggers"| D["VM Execution"]
        A <-->|"Supports"| E["Neural Network Modules"]
    end
    
    style A fill:#f8f8f8
    style B fill:#f8f8f8
    style C fill:#f8f8f8
    style D fill:#f8f8f8
    style E fill:#f8f8f8
```

- **Tensor System**: Autograd adds metadata to tensors and tracks operations on them
- **Operator System**: Backward functions use operators to compute gradients
- **VM Execution**: The backward pass is executed through OneFlow's virtual machine
- **Neural Network Modules**: Higher-level neural network components use Autograd for training

Sources:
- [oneflow/core/framework/instructions_builder.cpp:124-147](oneflow/core/framework/instructions_builder.cpp)
- [oneflow/core/autograd/gradient_funcs/concat.cpp:61-80](oneflow/core/autograd/gradient_funcs/concat.cpp)

## Summary

OneFlow's Autograd system provides efficient and flexible automatic differentiation capabilities:

1. Dynamically builds a computation graph during the forward pass
2. Records operations in `FunctionNode` objects with associated backward functions
3. Efficiently computes dependencies and executes backward functions in topological order
4. Accumulates gradients for leaf tensors and tensors with `retain_grad=True`
5. Supports both `backward()` for in-place gradient accumulation and `grad()` for retrieving gradients
6. Integrates with the rest of OneFlow to enable gradient-based optimization for neural networks

This system forms the core of OneFlow's ability to train neural networks using gradient-based optimization algorithms.

---

# Page: Operator System

# Operator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oneflow/core/framework/framework.h](oneflow/core/framework/framework.h)
- [oneflow/core/framework/infer_util.cpp](oneflow/core/framework/infer_util.cpp)
- [oneflow/core/framework/infer_util.h](oneflow/core/framework/infer_util.h)
- [oneflow/core/framework/op_kernel.cpp](oneflow/core/framework/op_kernel.cpp)
- [oneflow/core/framework/op_kernel.h](oneflow/core/framework/op_kernel.h)
- [oneflow/core/framework/op_kernel_infer_cache.cpp](oneflow/core/framework/op_kernel_infer_cache.cpp)
- [oneflow/core/framework/op_kernel_infer_cache.h](oneflow/core/framework/op_kernel_infer_cache.h)
- [oneflow/core/framework/user_op_conf.cpp](oneflow/core/framework/user_op_conf.cpp)
- [oneflow/core/framework/user_op_conf.h](oneflow/core/framework/user_op_conf.h)
- [oneflow/core/framework/user_op_conf.proto](oneflow/core/framework/user_op_conf.proto)
- [oneflow/core/framework/user_op_def.proto](oneflow/core/framework/user_op_def.proto)
- [oneflow/core/framework/user_op_registry.cpp](oneflow/core/framework/user_op_registry.cpp)
- [oneflow/core/framework/user_op_registry.h](oneflow/core/framework/user_op_registry.h)
- [oneflow/core/graph/exec_graph.cpp](oneflow/core/graph/exec_graph.cpp)
- [oneflow/core/graph/exec_graph.h](oneflow/core/graph/exec_graph.h)
- [oneflow/core/graph/op_graph.cpp](oneflow/core/graph/op_graph.cpp)
- [oneflow/core/graph/op_graph.h](oneflow/core/graph/op_graph.h)
- [oneflow/core/kernel/boxing_kernel.cpp](oneflow/core/kernel/boxing_kernel.cpp)
- [oneflow/core/kernel/cuda_graph_support.h](oneflow/core/kernel/cuda_graph_support.h)
- [oneflow/core/kernel/kernel.cpp](oneflow/core/kernel/kernel.cpp)
- [oneflow/core/kernel/kernel.h](oneflow/core/kernel/kernel.h)
- [oneflow/core/kernel/kernel.proto](oneflow/core/kernel/kernel.proto)
- [oneflow/core/kernel/kernel_context.h](oneflow/core/kernel/kernel_context.h)
- [oneflow/core/kernel/user_kernel.cpp](oneflow/core/kernel/user_kernel.cpp)
- [oneflow/core/kernel/user_kernel.h](oneflow/core/kernel/user_kernel.h)
- [oneflow/core/operator/op_attribute.proto](oneflow/core/operator/op_attribute.proto)
- [oneflow/core/operator/op_conf.proto](oneflow/core/operator/op_conf.proto)
- [oneflow/core/operator/operator.cpp](oneflow/core/operator/operator.cpp)
- [oneflow/core/operator/operator.h](oneflow/core/operator/operator.h)
- [oneflow/core/operator/user_op.cpp](oneflow/core/operator/user_op.cpp)
- [oneflow/core/operator/user_op.h](oneflow/core/operator/user_op.h)
- [oneflow/core/register/blob.cpp](oneflow/core/register/blob.cpp)
- [oneflow/core/register/blob.h](oneflow/core/register/blob.h)
- [oneflow/core/register/blob_desc.cpp](oneflow/core/register/blob_desc.cpp)
- [oneflow/core/register/blob_desc.h](oneflow/core/register/blob_desc.h)
- [oneflow/core/register/blob_desc.proto](oneflow/core/register/blob_desc.proto)
- [oneflow/user/ops/copy_op.cpp](oneflow/user/ops/copy_op.cpp)

</details>



The Operator System in OneFlow is a fundamental subsystem that defines the computational operations performed on tensors. It serves as the bridge between the Tensor System, which manages data representations, and the Kernel System, which implements the actual execution logic. This document explains the architecture, components, and processes of the Operator System.

## Purpose and Scope

The Operator System is responsible for:

1. Defining the interface for all computational operations
2. Managing operator configurations
3. Inferring shapes, data types, and other properties of tensors flowing through operators
4. Supporting distributed execution through SBP (Split, Broadcast, Partial) signatures
5. Connecting operators to form computation graphs

For information about tensor representation, see [Tensor System](#3). For details about operator execution implementation, see [Kernel System](#4.3).

## Operator System Architecture

The Operator System consists of several key components that work together to define computations and create an executable graph.

```mermaid
graph TD
    subgraph "Operator System"
        OperatorConf["OperatorConf (Configuration)"]
        Operator["Operator (Base Class)"]
        UserOp["UserOp"]
        SystemOp["SystemOp (Built-in)"]
        OpNode["OpNode"]
        OpEdge["OpEdge"]
        OpGraph["OpGraph"]
    end
    
    subgraph "Related Systems"
        Kernel["Kernel System"]
        Tensor["Tensor System"]
        BlobDesc["BlobDesc"]
    end
    
    OperatorConf -->|configures| Operator
    Operator -->|derives| UserOp
    Operator -->|derives| SystemOp
    OpNode -->|wraps| Operator
    OpEdge -->|connects| OpNode
    OpGraph -->|contains| OpNode
    OpGraph -->|contains| OpEdge
    Operator -->|uses| BlobDesc
    Operator -->|executed by| Kernel
    BlobDesc -->|describes| Tensor
```

Sources: [oneflow/core/operator/operator.h](), [oneflow/core/operator/operator.cpp](), [oneflow/core/graph/op_graph.h](), [oneflow/core/graph/op_graph.cpp]()

### Key Components

#### 1. Operator

The `Operator` class is the foundational component that defines what computation should be performed. It is an abstract base class from which all specific operator types are derived.

Key responsibilities:
- Managing input and output blobs
- Inferring shapes and data types of output blobs
- Supporting distributed execution through SBP signatures
- Providing a common interface for all computational operations

```mermaid
classDiagram
    class Operator {
        -op_conf_: shared_ptr~OperatorConf~
        -input_bns_: PbRpf~string~
        -output_bns_: PbRpf~string~
        -tmp_bns_: PbRpf~string~
        +Init(op_conf: OperatorConf): Maybe~void~
        +InferLogicalOutBlobDescsIf(): Maybe~void~
        +InferBlobDescsIf(): Maybe~void~
        +InferSbpSignatureIf(): Maybe~void~
        +input_bns(): PbRpf~string~
        +output_bns(): PbRpf~string~
    }
    
    class UserOp {
        +InitFromOpConf(): Maybe~void~
        +user_op_conf(): UserOpConfWrapper
    }
    
    class SystemOp {
        +InitFromOpConf(): Maybe~void~
    }
    
    Operator <|-- UserOp
    Operator <|-- SystemOp
```

Sources: [oneflow/core/operator/operator.h:41-342](), [oneflow/core/operator/user_op.h]()

#### 2. OperatorConf

The `OperatorConf` protobuf message defines the configuration of an operator, including its name, type, inputs, outputs, and attributes. It serves as a blueprint for creating operator instances.

Key fields:
```
message OperatorConf {
  required string name = 1;
  optional string device_tag = 4;
  repeated string ctrl_in_op_name = 7;
  optional int64 scope_symbol_id = 8;
  oneof op_type {
    // system ops
    VariableOpConf variable_conf = 122;
    InputOpConf input_conf = 137;
    OutputOpConf output_conf = 138;
    // user-defined ops
    UserOpConf user_conf = 199;
    // other system ops...
  }
}
```

Sources: [oneflow/core/operator/op_conf.proto:392-464]()

#### 3. OpGraph and OpNode

The `OpGraph` represents the entire computation graph composed of operators. Each node in the graph (`OpNode`) wraps an operator, and edges (`OpEdge`) represent data flow between operators.

Key responsibilities:
- Building the computation graph from operator configurations
- Inferring logical blob descriptions throughout the graph
- Managing dependencies between operators
- Supporting traversal and analysis of the computation graph

```mermaid
classDiagram
    class OpGraph {
        -op_name2op_node_: HashMap~string, OpNode*~
        +OpNode4OpName(name: string): OpNode*
        +GetLogicalBlobDesc(lbi: LogicalBlobId): BlobDesc&
        +Init(job: Job): Maybe~void~
        +InferLogicalBlobDesc(job: Job): Maybe~void~
    }
    
    class OpNode {
        -op_: shared_ptr~Operator~
        -parallel_desc_: Symbol~ParallelDesc~
        +LogicalBlobDesc4Lbi(lbi: LogicalBlobId): BlobDesc&
        +SbpParallel4Lbi(lbi: LogicalBlobId): SbpParallel&
        +NdSbp4Lbi(lbi: LogicalBlobId): NdSbp&
    }
    
    class OpEdge {
        -lbis_: shared_ptr~vector~LogicalBlobId~~
        -lbi2obn_: shared_ptr~HashMap~LogicalBlobId, string~~
        -lbi2ibns_: shared_ptr~HashMap~LogicalBlobId, vector~string~~~
        +lbis(): vector~LogicalBlobId~&
        +NeedBoxing(): bool
    }
    
    OpGraph o-- "many" OpNode
    OpGraph o-- "many" OpEdge
    OpNode -- OpEdge: connected by
```

Sources: [oneflow/core/graph/op_graph.h:34-160](), [oneflow/core/graph/op_graph.cpp:82-541]()

## Operator Lifecycle

The lifecycle of an operator in OneFlow involves several stages, from registration to execution:

```mermaid
sequenceDiagram
    participant User
    participant Registry
    participant OpGraph
    participant Operator
    participant Kernel
    
    User->>Registry: Register operator type
    Note over Registry: REGISTER_OP, REGISTER_USER_OP
    User->>OpGraph: Create operator instance
    OpGraph->>Operator: Construct operator
    Operator->>Operator: Init(op_conf)
    Operator->>Operator: InitFromOpConf()
    Operator->>Operator: InferLogicalOutBlobDescsIf()
    Operator->>Operator: InferSbpSignatureIf()
    OpGraph->>Kernel: Create kernel for operator
    Kernel->>Kernel: Init(kernel_conf)
    Kernel->>Kernel: Forward execution
    Note over Kernel: ForwardHeader(), ForwardDataContent()
```

Sources: [oneflow/core/operator/operator.cpp:63-75](), [oneflow/core/kernel/kernel.cpp:46-70]()

## Operator Configuration System

Operators are configured through protobuf messages that define their inputs, outputs, attributes, and other properties. The configuration system enables a declarative approach to building computational graphs.

```mermaid
classDiagram
    class OperatorConf {
        +string name
        +string device_tag
        +repeated string ctrl_in_op_name
        +oneof op_type
    }
    
    class UserOpConf {
        +string op_type_name
        +map<string, ListString> input
        +map<string, ListString> output
        +map<string, AttrValue> attr
    }
    
    class SystemOpConf {
        +various system op configurations
    }
    
    OperatorConf *-- UserOpConf: contains for user ops
    OperatorConf *-- SystemOpConf: contains for system ops
```

Sources: [oneflow/core/operator/op_conf.proto:392-464](), [oneflow/core/framework/user_op_conf.proto]()

## Operator Types

OneFlow supports two main categories of operators:

### 1. System Operators

Built-in operators provided by OneFlow for essential operations:
- `VariableOp`: Manages model parameters
- `InputOp`: Handles inputs to the model
- `OutputOp`: Handles outputs from the model
- `BoxingOp`: Redistribution in distributed training
- Various utility operators (`CopyOp`, `CastOp`, etc.)

System operators are registered with the `REGISTER_OP` macro and are defined in the core framework.

Sources: [oneflow/core/operator/op_conf.proto:29-463]()

### 2. User Operators

Custom operators defined through the user op registration API:
- Neural network layers (convolution, normalization, etc.)
- Mathematical operations (add, multiply, etc.)
- Data manipulation (reshape, transpose, etc.)

User operators are registered with the `REGISTER_USER_OP` macro and can be extended by users.

Sources: [oneflow/core/framework/user_op_registry.h](), [oneflow/user/ops/copy_op.cpp:52-72]()

## Operator Registration

Operators are registered with the framework to define their interface and behavior:

```cpp
// System operator registration
REGISTER_OP(OperatorConf::kXxxOpTypeCase, XxxOp);

// User operator registration
REGISTER_USER_OP("op_type_name")
    .Input("input_name")
    .Output("output_name")
    .Attr<AttrType>("attr_name", default_value)
    .SetTensorDescInferFn([](user_op::InferContext* ctx) {
        // Infer shapes and data types
        return Maybe<void>::Ok();
    })
    .SetGetSbpFn([](user_op::SbpContext* ctx) {
        // Define SBP signatures for distributed execution
        return Maybe<void>::Ok();
    });
```

Sources: [oneflow/core/operator/operator.h:372-386](), [oneflow/core/framework/user_op_registry.cpp:40-69]()

## Inference Mechanisms

Operators must implement several inference mechanisms:

### 1. Shape and Data Type Inference

Determines the shapes and data types of output blobs based on input blobs:

```cpp
// For system operators
Maybe<void> InferLogicalOutBlobDescs(
    const std::function<BlobDesc*(const std::string&)>& BlobDesc4BnInOp,
    const ParallelDesc& parallel_desc) const;

// For user operators
Maybe<void> InferLogicalTensorDesc(user_op::InferContext* ctx);
```

Sources: [oneflow/core/operator/operator.cpp:339-345](), [oneflow/user/ops/copy_op.cpp:52-56]()

### 2. SBP Inference

Determines how data is distributed for parallel execution:

```cpp
// For system operators
Maybe<void> GetSbpSignatures(
    const std::function<Maybe<const BlobDesc&>(const std::string&)>& LogicalBlobDesc4Ibn,
    SbpSignatureList* sbp_sig_list) const;

// For user operators
Maybe<void> GetSbp(user_op::SbpContext* ctx);
```

Sources: [oneflow/core/operator/operator.cpp:496-508](), [oneflow/user/ops/copy_op.cpp:63-73]()

## Distributed Execution (SBP System)

OneFlow uses the SBP (Split, Broadcast, Partial) concept for distributed execution. Each operator must define its SBP signatures, which specify how inputs and outputs are distributed across devices.

```mermaid
graph TD
    subgraph "SBP Types"
        Split["Split(axis)"]
        Broadcast["Broadcast"]
        Partial["Partial"]
    end
    
    subgraph "Operator"
        Input -->|SBP config| Op
        Op -->|SBP config| Output
    end
    
    SbpParallel -->|configures| Input
    SbpParallel -->|configures| Output
    
    Split -->|type of| SbpParallel
    Broadcast -->|type of| SbpParallel
    Partial -->|type of| SbpParallel
```

Sources: [oneflow/core/job/sbp_parallel.proto](), [oneflow/core/operator/operator.cpp:665-707]()

## Execution Process

Operators are executed through kernels, which implement the actual computation logic for specific devices:

1. **Kernel Creation**: A kernel is created for each operator based on its type and the target device.
2. **Initialization**: The kernel is initialized with the operator's configuration.
3. **Execution**: The kernel executes the operator's computation through:
   - `ForwardHeader()`: Infers and sets output shapes
   - `ForwardDataContent()`: Performs the actual computation
   - `BackwardDataContent()` (for training): Computes gradients

Sources: [oneflow/core/kernel/kernel.h:30-66](), [oneflow/core/kernel/kernel.cpp:59-79]()

## Blobs: The Data Containers

Operators process and produce `Blob` objects, which are containers for tensor data. The properties of blobs are described by `BlobDesc` objects, which include:

- Shape: The dimensions of the tensor
- Data type: The type of data (float, int, etc.)
- Memory format: How data is laid out in memory
- Stride: For non-contiguous tensors

```mermaid
classDiagram
    class Blob {
        -blob_desc_: BlobDesc*
        -dptr_: void*
        -header_ptr_: char*
        +data_type(): DataType
        +shape(): ShapeView&
        +dptr~T~(): T*
        +mut_dptr~T~(): T*
    }
    
    class BlobDesc {
        -shape_: Symbol~Shape~
        -stride_: Symbol~Stride~
        -data_type_: DataType
        -is_dynamic_: bool
        +shape(): Shape&
        +data_type(): DataType
        +is_dynamic(): bool
        +memory_format(): MemoryFormat
    }
    
    Blob o-- BlobDesc: described by
```

Sources: [oneflow/core/register/blob.h:47-142](), [oneflow/core/register/blob_desc.h:32-94]()

## User-Defined Operators

OneFlow allows users to define custom operators through the user op registration API. A user operator must provide:

1. Input and output specifications
2. Attribute specifications
3. Shape and data type inference function
4. SBP signature function
5. Kernel implementation for each supported device

Example of a simple user operator registration:

```cpp
REGISTER_USER_OP("add")
    .Input("x1")
    .Input("x2")
    .Output("y")
    .SetTensorDescInferFn([](user_op::InferContext* ctx) {
        ctx->SetOutputShape("y", 0, ctx->InputShape("x1", 0));
        ctx->SetOutputDType("y", 0, ctx->InputDType("x1", 0));
        return Maybe<void>::Ok();
    })
    .SetGetSbpFn([](user_op::SbpContext* ctx) {
        ctx->NewBuilder()
            .Split(user_op::OpArg("x1", 0), 0)
            .Split(user_op::OpArg("x2", 0), 0)
            .Split(user_op::OpArg("y", 0), 0)
            .Build();
        return Maybe<void>::Ok();
    });
```

Sources: [oneflow/core/framework/user_op_registry.cpp](), [oneflow/user/ops/copy_op.cpp:52-73]()

## Execution Graph Building

The process of building and optimizing the execution graph involves several steps:

1. **OpGraph Construction**: Building the graph from operator configurations
2. **Inference**: Inferring shapes, data types, and SBP signatures
3. **Graph Optimization**: Applying optimizations to the graph
4. **ExecGraph Creation**: Converting the OpGraph to an ExecGraph for execution
5. **Plan Generation**: Creating an execution plan

```mermaid
graph TD
    OperatorConf -->|configures| Operator
    Operator -->|added to| OpGraph
    OpGraph -->|infers shapes,<br>types, SBP| BlobDesc
    OpGraph -->|optimized to| ExecGraph
    ExecGraph -->|compiled to| Plan
    Plan -->|executed by| Runtime
```

Sources: [oneflow/core/graph/op_graph.cpp:183-207](), [oneflow/core/graph/exec_graph.h:52-95]()

## Summary

The Operator System is a fundamental component of OneFlow that defines computational operations on tensors. It provides a high-level abstraction for defining what computation should be performed, while the Kernel System handles how the computation is actually executed. Understanding the Operator System is essential for extending OneFlow with custom operators and optimizing performance.

The Operator System's architecture, with its clear separation of concerns and well-defined interfaces, enables the flexibility and performance required for modern deep learning frameworks. By supporting both system operators and user-defined operators, OneFlow can be extended to meet the needs of a wide range of applications.

Sources: [oneflow/core/operator/operator.h](), [oneflow/core/operator/operator.cpp](), [oneflow/core/graph/op_graph.h](), [oneflow/core/graph/op_graph.cpp]()

---

# Page: Operator Framework

# Operator Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oneflow/core/graph/exec_graph.cpp](oneflow/core/graph/exec_graph.cpp)
- [oneflow/core/graph/exec_graph.h](oneflow/core/graph/exec_graph.h)
- [oneflow/core/graph/op_graph.cpp](oneflow/core/graph/op_graph.cpp)
- [oneflow/core/graph/op_graph.h](oneflow/core/graph/op_graph.h)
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

</details>



This page documents the Operator Framework in OneFlow, which defines how computational operations are configured, represented, and executed within the system. The Operator Framework serves as a bridge between high-level APIs and low-level execution kernels, providing the foundation for computational graph construction and optimization.

## Overview

The Operator Framework implements the core computational abstraction in OneFlow. It consists of the following key components:

```mermaid
graph TD
    subgraph "Operator Framework Components"
        OperatorConf["OperatorConf<br>(Operation Configuration)"]
        OperatorClass["Operator<br>(Base Operator Class)"]
        OpGraph["OpGraph<br>(Operator Graph)"]
        ExecGraph["ExecGraph<br>(Execution Graph)"]
        Kernel["Kernel<br>(Operation Execution)"]
    end
    
    OperatorConf --> OperatorClass
    OperatorClass --> OpGraph
    OpGraph --> ExecGraph
    ExecGraph --> Kernel
    
    subgraph "Data Structures"
        BlobDesc["BlobDesc<br>(Tensor Metadata)"]
        Blob["Blob<br>(Tensor Data)"]
    end
    
    OperatorClass -.-> BlobDesc
    Kernel -.-> Blob
```

Sources: [oneflow/core/operator/operator.h:16-480](), [oneflow/core/operator/op_conf.proto:1-477](), [oneflow/core/kernel/kernel.h:16-148](), [oneflow/core/graph/op_graph.h:16-171]()

## Operator Configuration

At the root of the Operator Framework is the `OperatorConf` protocol buffer, which defines the configuration for all operator types in OneFlow. This proto message contains common fields like `name`, `device_tag`, and a oneof field `op_type` that specifies the particular operator type and its configuration.

```mermaid
graph TD
    subgraph "OperatorConf Structure"
        OpConf["OperatorConf"]
        Common["Common Fields:<br>name, device_tag, ctrl_in_op_name"]
        OpType["op_type (oneof)"]
        
        OpConf --> Common
        OpConf --> OpType
        
        OpType --> SystemOps["System Operators:<br>variable_conf, boxing_conf, etc."]
        OpType --> UserOp["user_conf (UserOpConf)"]
    end
```

The `OperatorConf` structure supports numerous operator types, including:

1. System operators like `variable_conf`, `tick_conf`, `boxing_conf`, etc.
2. Domain-specific operators like `dynamic_reshape_conf`, `identity_conf`, etc.
3. User-defined operators through `user_conf`

Sources: [oneflow/core/operator/op_conf.proto:391-466]()

## Base Operator Class

The `Operator` class is the foundation of all operators in OneFlow. It provides the interface and common functionality for operator implementation.

```mermaid
classDiagram
    class Operator {
        +shared_ptr~OperatorConf~ op_conf_
        +DeviceType device_type_
        +PbRpf~string~ input_bns_
        +PbRpf~string~ output_bns_
        +PbRpf~string~ tmp_bns_
        +Init(OperatorConf)
        +Init(shared_ptr~OperatorConf~)
        +InitFromOpConf()*
        +InferLogicalOutBlobDescs()
        +InferBlobDescsIf()
        +InferParallelSignatureIf()
        +InferSbpSignatureIf()
    }
```

Key methods of the `Operator` class include:

- **Init**: Initializes operator with its configuration
- **InitFromOpConf**: Pure virtual method that must be implemented by derived classes
- **InferLogicalOutBlobDescs**: Infers the shapes and types of output blobs
- **InferBlobDescsIf**: Infers physical blob descriptions for actual execution
- **InferParallelSignatureIf**: Infers parallel signatures for distributed execution
- **InferSbpSignatureIf**: Infers SBP signatures for parallel computation

Sources: [oneflow/core/operator/operator.h:41-342](), [oneflow/core/operator/operator.cpp:61-570]()

## Blob Naming Convention

OneFlow uses a specific naming convention for blobs (tensors) within operators:

```mermaid
graph TD
    subgraph "Blob Naming"
        BnInOp["bn_in_op<br>(Blob Name in Operator)"]
        Lbi["LogicalBlobId<br>(op_name, blob_name)"]
        
        BnInOp -->|"BnInOp2Lbi"| Lbi
        
        BnTypes["Blob Name Types"]
        BnTypes --> Ibn["Input Blob Names<br>(input_bns)"]
        BnTypes --> Obn["Output Blob Names<br>(output_bns)"]
        BnTypes --> Tbn["Temporary Blob Names<br>(tmp_bns)"]
    end
```

The blob naming system allows operators to:
- Reference input and output tensors with standardized names
- Map between internal names and logical blob identifiers
- Track data dependencies between operators

Sources: [oneflow/core/operator/operator.h:75-83](), [oneflow/core/operator/operator.cpp:77-101]()

## Operator Graph

The `OpGraph` represents a directed acyclic graph (DAG) of operators. It builds the computational graph from a job configuration and handles operations like shape inference and parallel strategy determination.

```mermaid
graph TD
    subgraph "OpGraph Structure"
        OpGraph["OpGraph"]
        OpNode["OpNode"]
        OpEdge["OpEdge"]
        
        OpGraph -->|"contains"| OpNode
        OpGraph -->|"contains"| OpEdge
        OpNode -->|"connected by"| OpEdge
        
        OpNode -->|"has"| Operator["Operator"]
        OpNode -->|"has"| ParallelDesc["ParallelDesc"]
        OpEdge -->|"contains"| Lbis["LogicalBlobIds"]
    end
```

Key functionality of `OpGraph`:
- **Init**: Constructs the graph from a job configuration
- **InitNodes/InitEdges**: Creates and connects operator nodes
- **InferLogicalBlobDesc**: Infers shapes and types for all blobs in the graph
- **InferTimeShape**: Infers time shapes for dynamic execution
- **InferOpNodeNdSbpSignature**: Determines parallel execution strategies

Sources: [oneflow/core/graph/op_graph.h:101-159](), [oneflow/core/graph/op_graph.cpp:183-567]()

## Execution Graph

The `ExecGraph` is derived from the `OpGraph` and represents the actual execution plan. It connects operators with register descriptions and prepares for kernel generation.

```mermaid
graph TD
    subgraph "Execution Graph"
        ExecGraph["ExecGraph"]
        ExecNode["ExecNode"]
        ExecEdge["ExecEdge"]
        
        ExecGraph -->|"contains"| ExecNode
        ExecGraph -->|"contains"| ExecEdge
        ExecNode -->|"connected by"| ExecEdge
        
        ExecNode -->|"has"| Operator
        ExecNode -->|"has"| RegstDesc["RegstDesc (Register Description)"]
        ExecEdge -->|"has"| Lbi["LogicalBlobId"]
    end
```

The `ExecNode` binds operator blob names with register descriptions and prepares for kernel configuration generation.

Sources: [oneflow/core/graph/exec_graph.h:52-94](), [oneflow/core/graph/exec_graph.cpp:23-197]()

## Kernel System

The `Kernel` class implements the actual computation for operators. Each operator type has corresponding kernel implementations for different devices.

```mermaid
graph TD
    subgraph "Kernel System"
        Kernel["Kernel (Base Class)"]
        KernelConf["KernelConf"]
        
        KernelConf -->|"configures"| Kernel
        
        Kernel -->|"launches"| Forward["Forward Execution"]
        Forward --> ForwardHeader["ForwardHeader<br>(Shape Inference)"]
        Forward --> ForwardDataContent["ForwardDataContent<br>(Computation)"]
        
        Kernel --> DeviceKernels["Device-specific Kernels<br>(CPU, GPU, etc.)"]
    end
```

Key methods of the `Kernel` class:
- **Init**: Initializes the kernel with its configuration
- **Launch**: Launches the kernel execution
- **Forward**: Performs both header (shape) and data content computation
- **ForwardHeader**: Sets up shapes of output blobs
- **ForwardDataContent**: Performs the actual tensor computation

Sources: [oneflow/core/kernel/kernel.h:30-66](), [oneflow/core/kernel/kernel.cpp:35-90]()

## Operator Registration

OneFlow provides a registration mechanism for operators and kernels. This enables extending the framework with new operators.

```mermaid
graph TD
    subgraph "Operator Registration"
        RegMacro["REGISTER_OP Macro"]
        OpCreator["Operator Creator"]
        
        RegMacro -->|"registers"| OpCreator
        
        KernelRegMacro["REGISTER_KERNEL Macro"]
        KernelCreator["Kernel Creator"]
        
        KernelRegMacro -->|"registers"| KernelCreator
        
        OpCreator -->|"creates"| Operator
        KernelCreator -->|"creates"| Kernel
    end
```

The registration system allows:
- Adding new operator types to the framework
- Providing kernel implementations for different devices and data types
- Specifying operator properties like CPU-only support

Sources: [oneflow/core/operator/operator.h:372-385](), [oneflow/core/kernel/kernel.h:68-71]()

## Blob and BlobDesc

The `Blob` class represents a tensor in OneFlow, while `BlobDesc` contains its metadata.

```mermaid
graph TD
    subgraph "Blob System"
        Blob["Blob"]
        BlobDesc["BlobDesc"]
        
        BlobDesc -->|"describes"| Blob
        
        BlobDesc --> Shape["Shape"]
        BlobDesc --> Stride["Stride"]
        BlobDesc --> DataType["DataType"]
        BlobDesc --> MemoryFormat["MemoryFormat"]
        
        Blob --> HeaderPtr["header_ptr (Shape Data)"]
        Blob --> Dptr["dptr (Tensor Data)"]
    end
```

`BlobDesc` properties:
- **shape**: Tensor dimensions
- **stride**: Memory layout
- **data_type**: Element data type
- **memory_format**: Memory organization (contiguous, etc.)
- **is_dynamic**: Whether shape can change

`Blob` functionality:
- Access to tensor data via `dptr()`/`mut_dptr()`
- Shape access via `shape_view()`/`mut_shape_view()`
- Memory management via header and body pointers

Sources: [oneflow/core/register/blob_desc.h:32-94](), [oneflow/core/register/blob.h:47-142]()

## Example Operator Execution Flow

The following diagram illustrates the flow from operator configuration to execution:

```mermaid
sequenceDiagram
    participant User
    participant OpConf as OperatorConf
    participant Operator
    participant OpGraph
    participant ExecGraph
    participant Kernel
    
    User->>OpConf: Define operator configuration
    OpConf->>Operator: Construct operator
    Operator->>OpGraph: Add to operator graph
    OpGraph->>Operator: Infer logical blob descriptions
    OpGraph->>ExecGraph: Compile to execution graph
    ExecGraph->>Kernel: Generate kernel configuration
    Kernel->>Kernel: Execute operation
```

This flow shows how the Operator Framework transforms high-level operator descriptions into concrete execution on hardware.

Sources: [oneflow/core/operator/operator.cpp:183-345](), [oneflow/core/graph/op_graph.cpp:183-190](), [oneflow/core/kernel/kernel.cpp:52-69]()

## Relationship with Other Systems

The Operator Framework interacts with several other OneFlow subsystems:

1. **Tensor System** (section 3): Operators consume and produce tensors
2. **Autograd System** (section 3.3): Operators participate in automatic differentiation
3. **Neural Networks** (section 5): Operators implement neural network layers
4. **Compilation Pipeline** (section 2.1): OpGraph is an intermediate representation
5. **Execution Model** (section 2.2): Kernels are the execution units

Sources: [oneflow/core/graph/op_graph.cpp:376-419](), [oneflow/core/operator/operator.cpp:425-434]()

## Summary

The Operator Framework is a core component of OneFlow that:
1. Defines the configuration, representation, and execution of operators
2. Provides infrastructure for shape inference and parallel execution
3. Bridges high-level APIs with low-level device execution
4. Enables graph-based optimization and distributed execution

This framework allows OneFlow to efficiently execute complex computational graphs on various hardware platforms while supporting advanced features like distributed training and dynamic shapes.

---

# Page: User-Defined Operators

# User-Defined Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oneflow/core/framework/framework.h](oneflow/core/framework/framework.h)
- [oneflow/core/framework/infer_util.cpp](oneflow/core/framework/infer_util.cpp)
- [oneflow/core/framework/infer_util.h](oneflow/core/framework/infer_util.h)
- [oneflow/core/framework/op_kernel.cpp](oneflow/core/framework/op_kernel.cpp)
- [oneflow/core/framework/op_kernel.h](oneflow/core/framework/op_kernel.h)
- [oneflow/core/framework/op_kernel_infer_cache.cpp](oneflow/core/framework/op_kernel_infer_cache.cpp)
- [oneflow/core/framework/op_kernel_infer_cache.h](oneflow/core/framework/op_kernel_infer_cache.h)
- [oneflow/core/framework/user_op_conf.cpp](oneflow/core/framework/user_op_conf.cpp)
- [oneflow/core/framework/user_op_conf.h](oneflow/core/framework/user_op_conf.h)
- [oneflow/core/framework/user_op_conf.proto](oneflow/core/framework/user_op_conf.proto)
- [oneflow/core/framework/user_op_def.proto](oneflow/core/framework/user_op_def.proto)
- [oneflow/core/framework/user_op_registry.cpp](oneflow/core/framework/user_op_registry.cpp)
- [oneflow/core/framework/user_op_registry.h](oneflow/core/framework/user_op_registry.h)
- [oneflow/core/kernel/cuda_graph_support.h](oneflow/core/kernel/cuda_graph_support.h)
- [oneflow/core/kernel/kernel_context.h](oneflow/core/kernel/kernel_context.h)
- [oneflow/core/kernel/user_kernel.cpp](oneflow/core/kernel/user_kernel.cpp)
- [oneflow/core/kernel/user_kernel.h](oneflow/core/kernel/user_kernel.h)
- [oneflow/core/operator/user_op.cpp](oneflow/core/operator/user_op.cpp)
- [oneflow/core/operator/user_op.h](oneflow/core/operator/user_op.h)
- [oneflow/user/ops/copy_op.cpp](oneflow/user/ops/copy_op.cpp)

</details>



## Purpose and Scope

This document explains how to create and use custom operators in OneFlow. User-defined operators extend OneFlow's functionality, allowing users to implement operations not available in the standard library. This page covers the architecture, registration process, implementation requirements, and execution flow of user-defined operators in OneFlow.

For information about the overall operator framework, see [Operator Framework](#4.1). For details about operator kernel implementation, see [Kernels](#4.3).

## Architecture Overview

User-defined operators in OneFlow follow a structured approach that separates operator definition, registration, and execution. The architecture consists of several key components working together to enable custom operations:

```mermaid
graph TD
    subgraph "Registration Phase"
        OpRegistry["OpRegistry"]
        UserOpRegistryManager["UserOpRegistryManager"]
        OpRegistryResult["OpRegistryResult"]
        UserOpDef["UserOpDef (Proto)"]
    end
    
    subgraph "Configuration Phase"
        UserOpConfWrapper["UserOpConfWrapper"]
        UserOpConf["UserOpConf (Proto)"]
    end
    
    subgraph "Operator Phase"
        UserOp["UserOp"]
        CheckAttrFn["CheckAttrFn"]
        InferFunctions["Inference Functions"]
    end
    
    subgraph "Kernel Phase"
        UserKernel["UserKernel"]
        OpKernel["user_op::OpKernel"]
        KernelRegistry["KernelRegistryResult"]
        KernelContexts["KernelContext Classes"]
    end
    
    OpRegistry --> |"builds"| OpRegistryResult
    OpRegistry --> |"defines"| UserOpDef
    UserOpRegistryManager --> |"manages"| OpRegistryResult
    
    UserOpConf --> UserOpConfWrapper
    UserOpConfWrapper --> UserOp
    
    OpRegistryResult --> |"used by"| UserOp
    UserOp --> |"creates"| UserKernel
    OpKernel --> |"implemented by"| UserKernel
    
    InferFunctions --> UserOp
    CheckAttrFn --> UserOp
    
    KernelContexts --> OpKernel
    KernelRegistry --> OpKernel
```

Sources: 
- [oneflow/core/framework/user_op_registry.h]()
- [oneflow/core/operator/user_op.h]()
- [oneflow/core/kernel/user_kernel.h]()
- [oneflow/core/framework/op_kernel.h]()

## Lifecycle of a User-Defined Operator

The lifecycle of a user-defined operator follows these key stages:

```mermaid
flowchart LR
    subgraph "1. Registration"
        A["Define Op\nProperties"]
        B["Register\nInference Functions"]
        C["Register Op\nwith Registry"]
    end
    
    subgraph "2. Configuration"
        D["Create Op\nConfiguration"]
        E["Set Inputs/Outputs"]
        F["Set Attributes"]
    end
    
    subgraph "3. Compilation"
        G["Shape/Type\nInference"]
        H["SBP Signature\nInference"]
        I["Create Kernel\nInstance"]
    end
    
    subgraph "4. Execution"
        J["Initialize\nKernel"]
        K["Infer\nRuntime Shapes"]
        L["Execute\nComputation"]
    end
    
    A --> B --> C
    C --> D
    D --> E --> F
    F --> G --> H --> I
    I --> J --> K --> L
```

Sources:
- [oneflow/core/operator/user_op.cpp]()
- [oneflow/core/kernel/user_kernel.cpp]()

## Registration Process

### Creating an Operator Registry

To define a new operator, you must create an operator registry that specifies the operator's name, inputs, outputs, attributes, and inference functions.

```mermaid
graph TD
    OpRegistry[("OpRegistry\nClass")]
    UserOp[("User-Defined\nOperator")]
    
    subgraph "Registration Methods"
        Name["Name(op_type_name)"]
        Input["Input(arg_name)"]
        Output["Output(arg_name)"]
        Attr["Attr(name, type, default_val)"]
        SetTensorDescInferFn["SetTensorDescInferFn(fn)"]
        SetDataTypeInferFn["SetDataTypeInferFn(fn)"]
        SetGetSbpFn["SetGetSbpFn(fn)"]
        Finish["Finish()"]
    end
    
    OpRegistry --> Name
    Name --> Input
    Input --> Output
    Output --> Attr
    Attr --> SetTensorDescInferFn
    SetTensorDescInferFn --> SetDataTypeInferFn
    SetDataTypeInferFn --> SetGetSbpFn
    SetGetSbpFn --> Finish
    
    Finish --> UserOp
```

Sources:
- [oneflow/core/framework/user_op_registry.h]()
- [oneflow/core/framework/user_op_registry.cpp]()

Example operator registration:

```cpp
REGISTER_USER_OP("my_custom_op")
    .Input("input")
    .Output("output")
    .Attr<float>("scale", 1.0)
    .SetTensorDescInferFn([](user_op::InferContext* ctx) -> Maybe<void> {
      const Shape& input_shape = ctx->InputShape("input", 0);
      Shape* output_shape = ctx->MutOutputShape("output", 0);
      *output_shape = input_shape;
      return Maybe<void>::Ok();
    })
    .SetDataTypeInferFn([](user_op::InferContext* ctx) -> Maybe<void> {
      ctx->SetOutputDType("output", 0, ctx->InputDType("input", 0));
      return Maybe<void>::Ok();
    })
    .SetGetSbpFn([](user_op::SbpContext* ctx) -> Maybe<void> {
      ctx->NewBuilder()
          .Split(ctx->inputs(), 0)
          .Split(ctx->outputs(), 0)
          .Build();
      return Maybe<void>::Ok();
    });
```

### Required Inference Functions

Every user-defined operator must implement several inference functions:

1. **Tensor Shape Inference**: Determines output tensor shapes based on input shapes
2. **Data Type Inference**: Determines output data types based on input types
3. **SBP Signature Inference**: Defines how the operator works in distributed execution

Sources:
- [oneflow/core/framework/infer_util.h]()
- [oneflow/core/operator/user_op.cpp:754-792]()

## Key Components

### OpRegistry

`OpRegistry` is the class used to define the properties of a user operator, including its name, inputs, outputs, attributes, and inference functions. It provides a fluent interface for operator definition.

### UserOp

`UserOp` is the implementation of the user-defined operator that integrates with OneFlow's operator system. It handles:

- Initialization from operator configuration
- Shape and data type inference
- SBP signature inference
- Creation of kernel configurations

Sources:
- [oneflow/core/operator/user_op.h]()
- [oneflow/core/operator/user_op.cpp]()

### UserKernel

`UserKernel` is the kernel implementation for user-defined operators. It manages:

- Initialization of computation contexts
- Shape inference at runtime
- Execution of the actual computation

Sources:
- [oneflow/core/kernel/user_kernel.h]()
- [oneflow/core/kernel/user_kernel.cpp]()

## Context Classes for Different Phases

OneFlow provides different context classes for different phases of operator execution:

```mermaid
classDiagram
    class KernelContext {
        +stream() ep::Stream*
        +BnInOp2Blob(bn) Blob*
        +state() KernelState*
    }
    
    class InferContext {
        +InputTensorDesc(name, index) TensorDesc
        +OutputTensorDesc(name, index) TensorDesc
        +InputShape(name, index) Shape
        +OutputShape(name, index) Shape
        +InputDType(name, index) DataType
        +OutputDType(name, index) DataType
        +Attr(name) T
    }
    
    class KernelInitContext {
        +device_type() DeviceType
        +TensorDesc4ArgNameAndIndex(name, index) TensorDesc*
        +parallel_ctx() ParallelContext
        +Attr(name) T
    }
    
    class KernelComputeContext {
        +Tensor4ArgNameAndIndex(name, index) Tensor*
        +stream() ep::Stream*
        +device_type() DeviceType
        +Attr(name) T
    }
    
    InferContext <|-- UserOpInferContext
    KernelInitContext <|-- UserKernelInitContext
    KernelComputeContext <|-- UserKernelComputeContext
```

Sources:
- [oneflow/core/framework/op_kernel.h]()
- [oneflow/core/framework/infer_util.h]()
- [oneflow/core/kernel/user_kernel.cpp]()

## Implementing a Kernel

To implement a kernel for a user-defined operator, you need to:

1. Create a class that inherits from `user_op::OpKernel`
2. Implement the `Compute` method
3. Register the kernel with OneFlow

Example kernel implementation:

```cpp
class MyCustomOpKernel final : public user_op::OpKernel {
 public:
  MyCustomOpKernel() = default;
  ~MyCustomOpKernel() override = default;

 private:
  void Compute(user_op::KernelComputeContext* ctx) const override {
    const user_op::Tensor* input = ctx->Tensor4ArgNameAndIndex("input", 0);
    user_op::Tensor* output = ctx->Tensor4ArgNameAndIndex("output", 0);
    
    // Implement computation logic here...
    
    // Example: simple element-wise scaling
    const float scale = ctx->Attr<float>("scale");
    const int64_t elem_cnt = input->shape_view().elem_cnt();
    
    // For CPU implementation example
    const float* input_ptr = input->dptr<float>();
    float* output_ptr = output->mut_dptr<float>();
    
    for (int64_t i = 0; i < elem_cnt; ++i) {
      output_ptr[i] = input_ptr[i] * scale;
    }
  }
  
  bool AlwaysComputeWhenAllOutputsEmpty() const override { return false; }
};

REGISTER_USER_KERNEL("my_custom_op")
    .SetCreateFn<MyCustomOpKernel>()
    .SetIsMatchedHob((user_op::HobDeviceType() == DeviceType::kCPU)
                    && (user_op::HobDataType("input", 0) == DataType::kFloat));
```

Sources:
- [oneflow/core/framework/op_kernel.h]()
- [oneflow/user/ops/copy_op.cpp]() (example of a user op implementation)

## Execution Flow

The execution flow of a user-defined operator involves several steps:

```mermaid
sequenceDiagram
    participant User as User
    participant OpReg as OpRegistry
    participant RegMgr as UserOpRegistryManager
    participant Op as UserOp
    participant Kernel as UserKernel
    
    User->>OpReg: Register Op with inference functions
    OpReg->>RegMgr: Store in registry
    User->>Op: Create op configuration
    
    Op->>Op: Initialize from configuration
    Op->>Op: Infer logical output blob descriptors
    Op->>Op: Infer physical output blob descriptors
    Op->>Kernel: Create kernel configuration
    
    Kernel->>Kernel: Initialize kernel
    Kernel->>Kernel: Create contexts
    Kernel->>Kernel: Forward computation
```

Sources:
- [oneflow/core/operator/user_op.cpp:684-792]()
- [oneflow/core/kernel/user_kernel.cpp:670-728]()

## Context Hierarchy and Data Flow

The following diagram illustrates how data flows through different contexts during the execution of a user-defined operator:

```mermaid
graph TD
    subgraph "Registration"
        OpRegistry["OpRegistry"]
        OpRegResult["OpRegistryResult"]
        OpRegistry -->|"stores inference functions"| OpRegResult
    end
    
    subgraph "Operator"
        UserOp["UserOp"]
        InferCtx["UserOpInferContext"]
        UserOp -->|"creates"| InferCtx
        OpRegResult -->|"provides functions"| UserOp
    end
    
    subgraph "Kernel"
        UserKernel["UserKernel"]
        InitCtx["UserKernelInitContext"]
        CompCtx["UserKernelComputeContext"]
        InferKernelCtx["UserKernelInferContext"]
        
        UserKernel -->|"creates"| InitCtx
        UserKernel -->|"creates"| CompCtx
        UserKernel -->|"creates"| InferKernelCtx
    end
    
    subgraph "Execution"
        OpKernel["user_op::OpKernel"]
        TensorData["Tensor Data"]
        
        OpKernel -->|"computes"| TensorData
        CompCtx -->|"provides access to"| TensorData
        InferKernelCtx -->|"updates shapes for"| TensorData
    end
    
    UserOp -->|"creates configuration for"| UserKernel
    InferCtx -->|"informs"| InferKernelCtx
    UserKernel -->|"executes"| OpKernel
```

Sources:
- [oneflow/core/operator/user_op.cpp]()
- [oneflow/core/kernel/user_kernel.cpp]()

## State Management

User-defined operators can manage state through the `OpKernelState` and `OpKernelCache` mechanisms. This allows operators to maintain information between initializations and computations.

```mermaid
graph TD
    OpKernel["user_op::OpKernel"]
    State["user_op::OpKernelState"]
    Cache["user_op::OpKernelCache"]
    
    subgraph "Initialization"
        CreateState["CreateOpKernelState()"]
        InitCache["InitOpKernelCache()"]
    end
    
    subgraph "Computation"
        Compute["Compute(ctx, state, cache)"]
    end
    
    OpKernel -->|"implements"| CreateState
    OpKernel -->|"implements"| InitCache
    OpKernel -->|"implements"| Compute
    
    CreateState -->|"creates"| State
    InitCache -->|"creates"| Cache
    
    State -->|"used by"| Compute
    Cache -->|"used by"| Compute
```

Sources:
- [oneflow/core/framework/op_kernel.h:262-280]()
- [oneflow/core/kernel/user_kernel.cpp:688-696]()

## Advanced Features

### Operator Checks and Validations

OneFlow provides mechanisms to validate operator configurations:

1. **CheckAttrFn**: Validates operator attributes
2. **Input and Output Validators**: Ensures inputs and outputs match expectations

Sources:
- [oneflow/core/framework/user_op_conf.cpp:202-242]()

### Distributed Execution Support

User-defined operators can support distributed execution through SBP (Split, Broadcast, Partial-sum) signatures:

1. **GetSbpFn**: Specifies valid SBP signatures for the operator
2. **NdSbpInferFn**: Supports multi-dimensional distribution strategies

Sources:
- [oneflow/core/operator/user_op.cpp:836-885]()

### CUDA Graph Support

User-defined operators can optionally support CUDA Graphs for improved GPU performance by implementing the `CudaGraphSupport` interface:

```cpp
class MyCudaGraphSupportKernel : public user_op::OpKernel, public user_op::CudaGraphSupport {
 public:
  bool IsCudaGraphSupported(user_op::KernelInitContext* ctx, 
                           user_op::OpKernelState* state) const override {
    // Return true if CUDA Graph is supported
    return true;
  }
  
  // Other methods...
};
```

Sources:
- [oneflow/core/kernel/cuda_graph_support.h]()
- [oneflow/core/kernel/user_kernel.cpp]()

## Best Practices

1. **Comprehensive Shape Inference**: Implement robust shape inference that handles all possible input shapes
2. **Data Type Support**: Handle all relevant data types or provide clear error messages for unsupported types
3. **Efficient Implementation**: Optimize performance for target devices (CPU/GPU)
4. **Error Handling**: Use OneFlow's `Maybe<T>` pattern for proper error propagation
5. **Documentation**: Document operator behavior, input/output requirements, and attribute meanings

## Comparison with Built-in Operators

The user-defined operator system follows the same principles as OneFlow's built-in operators but with a more flexible registration interface. The main difference is that user-defined operators:

1. Are registered at runtime rather than compile time
2. Use the OneFlow user operator registration API
3. Allow for custom implementations of kernels and inference functions

| Feature | Built-in Operators | User-Defined Operators |
|---------|-------------------|------------------------|
| Registration | Internal C++ registration | User API registration |
| Extensibility | Fixed implementation | Customizable |
| Performance | Highly optimized | Depends on implementation |
| Integration | Deep system integration | API-level integration |
| Inference Functions | Pre-implemented | Must be provided by user |
| SBP Support | Built-in | Must be implemented by user |

Sources:
- [oneflow/core/operator/user_op.h]()
- [oneflow/core/framework/user_op_registry.h]()

---

# Page: Kernels

# Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oneflow/core/graph/exec_graph.cpp](oneflow/core/graph/exec_graph.cpp)
- [oneflow/core/graph/exec_graph.h](oneflow/core/graph/exec_graph.h)
- [oneflow/core/graph/op_graph.cpp](oneflow/core/graph/op_graph.cpp)
- [oneflow/core/graph/op_graph.h](oneflow/core/graph/op_graph.h)
- [oneflow/core/kernel/boxing_kernel.cpp](oneflow/core/kernel/boxing_kernel.cpp)
- [oneflow/core/kernel/kernel.cpp](oneflow/core/kernel/kernel.cpp)
- [oneflow/core/kernel/kernel.h](oneflow/core/kernel/kernel.h)
- [oneflow/core/kernel/kernel.proto](oneflow/core/kernel/kernel.proto)
- [oneflow/core/kernel/kernel_util.cpp](oneflow/core/kernel/kernel_util.cpp)
- [oneflow/core/kernel/kernel_util.h](oneflow/core/kernel/kernel_util.h)
- [oneflow/core/operator/op_attribute.proto](oneflow/core/operator/op_attribute.proto)
- [oneflow/core/operator/op_conf.proto](oneflow/core/operator/op_conf.proto)
- [oneflow/core/operator/operator.cpp](oneflow/core/operator/operator.cpp)
- [oneflow/core/operator/operator.h](oneflow/core/operator/operator.h)
- [oneflow/core/register/blob.cpp](oneflow/core/register/blob.cpp)
- [oneflow/core/register/blob.h](oneflow/core/register/blob.h)
- [oneflow/core/register/blob_desc.cpp](oneflow/core/register/blob_desc.cpp)
- [oneflow/core/register/blob_desc.h](oneflow/core/register/blob_desc.h)
- [oneflow/core/register/blob_desc.proto](oneflow/core/register/blob_desc.proto)

</details>



Kernels in OneFlow are the computational components that implement operators on specific device types and data types. While operators define the logical computation (the "what"), kernels execute the actual implementation (the "how") on hardware devices like CPUs and GPUs. This document explains the kernel system architecture, execution flow, memory operations, and implementation patterns.

## Kernel Architecture

### Overview

In OneFlow, kernels are organized in a hierarchical structure. At the foundation is the `Kernel` base class, which defines the interface for all kernel implementations. Specific kernels are then derived for different operators and device types.

```mermaid
classDiagram
    class Kernel {
        -KernelConf kernel_conf_
        -RuntimeBlobShapeInferHelper shape_infer_helper_
        +Init(KernelConf, KernelContext*)
        +Launch(KernelContext*) const
        +Forward(KernelContext*) const
        +ForwardHeader(KernelContext*) const
        +ForwardShape(KernelContext*) const
        +ForwardDataContent(KernelContext*) const virtual
    }
    
    class BoxingKernel~T~ {
        -PbRpf~string~ ibn_0_
        -PbRpf~string~ obn_0_
        +VirtualKernelInit(KernelContext*)
        +ForwardDataContent(KernelContext*) const
    }
    
    class UserKernel~device_type,dtype~ {
        +VirtualKernelInit(KernelContext*)
        +ForwardDataContent(KernelContext*) const
    }
    
    class OtherSpecializedKernel {
        +ForwardDataContent(KernelContext*) const
    }
    
    Kernel <|-- BoxingKernel~T~
    Kernel <|-- UserKernel~device_type,dtype~
    Kernel <|-- OtherSpecializedKernel
```

Sources:
- [oneflow/core/kernel/kernel.h:30-66](oneflow/core/kernel/kernel.h:30-66)
- [oneflow/core/kernel/kernel.cpp:35-79](oneflow/core/kernel/kernel.cpp:35-79)
- [oneflow/core/kernel/boxing_kernel.cpp:27-39](oneflow/core/kernel/boxing_kernel.cpp:27-39)

### Kernel Base Class

The base `Kernel` class defines the common interface and functionality:

```cpp
class Kernel {
 public:
  OF_DISALLOW_COPY_AND_MOVE(Kernel);
  virtual ~Kernel();

  void Init(const KernelConf& kernel_conf, KernelContext* ctx);
  void Launch(KernelContext* ctx) const;

  // Core methods for kernel execution
  virtual void Forward(KernelContext* ctx) const;
  virtual void ForwardHeader(KernelContext* ctx) const;
  virtual void ForwardShape(KernelContext* ctx) const;
  virtual void ForwardDataContent(KernelContext* ctx) const = 0;
  virtual bool IsStateless() const { return false; }
};
```

Key components of the `Kernel` class:

1. **Initialization**: The `Init` method initializes the kernel with a configuration and context
2. **Launch**: The entry point for kernel execution
3. **Forward methods**: 
   - `Forward`: Manages the overall forward computation
   - `ForwardHeader`: Handles shape propagation
   - `ForwardDataContent`: Pure virtual method that derived kernels must implement for the actual computation

Sources:
- [oneflow/core/kernel/kernel.h:30-66](oneflow/core/kernel/kernel.h:30-66)
- [oneflow/core/kernel/kernel.cpp:35-79](oneflow/core/kernel/kernel.cpp:35-79)

### Kernel Configuration

Each kernel is configured by a `KernelConf` protobuf message, which contains:

- Data type information
- Operation attributes
- Parallel context
- Device-specific configuration

```mermaid
graph TD
    subgraph "KernelConf"
        DataType["data_type"]
        DTypeSignature["dtype_signature"]
        ParallelContext["parallel_ctx"]
        OpAttribute["op_attribute"]
        KernelTypeSubconf["kernel_type (oneof)"]
    end
    
    KernelTypeSubconf --> UserConf["user_conf"]
    KernelTypeSubconf --> DecodeRandomConf["decode_random_conf"]
    KernelTypeSubconf --> OtherSpecificConfs["...other specific confs"]
    
    OpAttribute --> OperatorConf["op_conf"]
    OpAttribute --> InputBns["input_bns"]
    OpAttribute --> OutputBns["output_bns"]
```

Sources:
- [oneflow/core/kernel/kernel.proto:35-51](oneflow/core/kernel/kernel.proto:35-51)

### Kernel Registration System

OneFlow uses a macro-based registration system to associate kernel implementations with operator types, device types, and data types:

```cpp
// Register a kernel for a specific operator type
#define REGISTER_KERNEL(k, KernelType) \
  REGISTER_CLASS_WITH_ARGS(int32_t, k, Kernel, KernelType, const KernelConf&)

// Register a kernel creator function for a specific operator type
#define REGISTER_KERNEL_CREATOR(k, f) \
  REGISTER_CLASS_CREATOR(int32_t, k, Kernel, f, const KernelConf&)
```

For registering device and data type specific kernels, OneFlow provides helper macros:

```cpp
// Register a kernel for all device types and specified data types
#define ADD_DEFAULT_KERNEL_CREATOR(op_type_case, kernel_class, data_type_seq)
  
// Register a kernel for all device types
#define ADD_DEVICE_TYPE_KERNEL_CREATOR(op_type_case, kernel_class)
  
// Register a CPU-specific kernel for various data types
#define ADD_CPU_DEFAULT_KERNEL_CREATOR(op_type_case, kernel_class, data_type_seq)
```

Sources:
- [oneflow/core/kernel/kernel.h:68-146](oneflow/core/kernel/kernel.h:68-146)
- [oneflow/core/kernel/boxing_kernel.cpp:239-240](oneflow/core/kernel/boxing_kernel.cpp:239-240)

## Relationship Between Operators and Kernels

Operators define the logical computation while kernels implement the actual computation on specific devices. The relationship is illustrated below:

```mermaid
graph TD
    subgraph "Operator System"
        OpConf["OperatorConf"]
        Operator["Operator"]
        OpGraph["OpGraph"]
    end
    
    subgraph "Kernel System"
        KernelConf["KernelConf"]
        Kernel["Kernel"]
        ExecNode["ExecNode"]
        ExecGraph["ExecGraph"]
    end
    
    OpConf --> Operator
    Operator --> OpGraph
    
    Operator -->|"GenKernelConf()"| KernelConf
    KernelConf -->|"ConstructKernel()"| Kernel
    
    ExecNode -->|"contains"| Operator
    ExecNode -->|"launches"| Kernel
    ExecGraph -->|"contains"| ExecNode
```

Key steps in the operator-to-kernel workflow:

1. `Operator` generates a `KernelConf` using its `GenKernelConf` method
2. `ConstructKernel` creates a kernel instance based on the `KernelConf`
3. The kernel is executed in the context of an `ExecNode` that contains the corresponding operator

Sources:
- [oneflow/core/operator/operator.h:165-166](oneflow/core/operator/operator.h:165-166)
- [oneflow/core/kernel/kernel.cpp:81-90](oneflow/core/kernel/kernel.cpp:81-90)
- [oneflow/core/graph/exec_graph.h:52-94](oneflow/core/graph/exec_graph.h:52-94)

## Kernel Execution Flow

The kernel execution process follows a well-defined flow:

```mermaid
sequenceDiagram
    participant ExecNode
    participant Kernel
    participant Shape as "Shape Inference Helper"
    participant Context as "Kernel Context"
    participant Blob as "Input/Output Blobs"
    
    ExecNode->>Kernel: Init(kernel_conf, ctx)
    Kernel->>Kernel: InitBase(kernel_conf)
    Kernel->>Kernel: VirtualKernelInit(ctx)
    
    ExecNode->>Kernel: Launch(ctx)
    Kernel->>Context: WillForward()
    Kernel->>Kernel: Forward(ctx)
    
    Kernel->>Context: WillForwardHeader()
    Kernel->>Kernel: ForwardHeader(ctx)
    
    Kernel->>Shape: InferShape()
    Shape->>Blob: Update Shape Info
    
    Kernel->>Context: DidForwardHeader()
    
    Kernel->>Context: WillForwardDataContent()
    Kernel->>Kernel: ForwardDataContent(ctx)
    Note over Kernel: Derived kernel implements specific computation
    Kernel->>Blob: Read/Write Data
    
    Kernel->>Context: DidForwardDataContent()
    Kernel->>Context: DidForward()
```

Important stages in kernel execution:

1. **Initialization**: The kernel is initialized with a `KernelConf` and context
2. **Launch**: The entry point for execution
3. **Forward**: The main execution process
   - **ForwardHeader**: Handles shape inference and propagation
   - **ForwardDataContent**: Performs the actual computation on data

Sources:
- [oneflow/core/kernel/kernel.cpp:35-79](oneflow/core/kernel/kernel.cpp:35-79)
- [oneflow/core/graph/exec_graph.h:52-94](oneflow/core/graph/exec_graph.h:52-94)

## Memory Management in Kernels

Kernels operate on data through Blobs, which are containers for tensors with shape and metadata information.

```mermaid
graph TB
    subgraph "Kernel Memory Operations"
        Kernel
        AutoMemcpy
        AutoMemset
    end
    
    subgraph "Blob System"
        Blob
        BlobDesc
        ShapeView
        MemoryCase
    end
    
    Kernel -->|"reads from"| Blob
    Kernel -->|"writes to"| Blob
    Kernel -->|"uses"| AutoMemcpy
    Kernel -->|"uses"| AutoMemset
    
    Blob -->|"has"| BlobDesc
    Blob -->|"has"| ShapeView
    Blob -->|"has"| MemoryCase
    
    BlobDesc -->|"describes"| Shape
    BlobDesc -->|"describes"| DataType
    BlobDesc -->|"describes"| MemoryFormat
```

Key memory operations:

1. **Data Access**: 
   - Reading data: `blob->dptr<T>()`
   - Writing data: `blob->mut_dptr<T>()`

2. **Memory Transfer**:
   - `AutoMemcpy`: Copies data between memory locations, handling different device types
   - `AutoMemset`: Sets memory to a specific value

3. **Blob Management**:
   - Shape access and modification
   - Memory layout and stride handling
   - Device memory case handling

Sources:
- [oneflow/core/register/blob.h:46-142](oneflow/core/register/blob.h:46-142)
- [oneflow/core/kernel/kernel_util.cpp:27-69](oneflow/core/kernel/kernel_util.cpp:27-69)
- [oneflow/core/kernel/kernel_util.h:35-41](oneflow/core/kernel/kernel_util.h:35-41)

## Example Kernel Implementation: BoxingKernel

The `BoxingKernel` is an example of a specialized kernel that handles data redistribution operations like concat, split, add, and clone:

```cpp
template<typename T>
class BoxingKernel final : public Kernel {
 public:
  OF_DISALLOW_COPY_AND_MOVE(BoxingKernel);
  BoxingKernel() = default;
  ~BoxingKernel() = default;

 private:
  void VirtualKernelInit(KernelContext* ctx) override;
  void ForwardDataContent(KernelContext* ctx) const override;

  PbRpf<std::string> ibn_0_;
  PbRpf<std::string> obn_0_;
};
```

The `BoxingKernel` implements operations for data redistribution:

1. **Concat and Split**: Combines multiple input tensors and splits them
2. **Add**: Sums multiple input tensors
3. **Clone**: Duplicates input tensors

Implementation pattern:

1. **Initialization**: Store input and output blob names
2. **ForwardDataContent**: Based on boxing configuration in `op_conf()`, perform the appropriate redistribution operation:
   - `ConcatSplitDataContent`: Handles concatenation and splitting
   - `CalcSumOfBlobs`: Adds multiple blobs
   - `CopyFromFirstToOtherBlobs`: Clones data to multiple outputs

Sources:
- [oneflow/core/kernel/boxing_kernel.cpp:27-242](oneflow/core/kernel/boxing_kernel.cpp:27-242)

## Implementing Custom Kernels

To implement a custom kernel in OneFlow:

1. **Create a Kernel Class**: Derive from `Kernel` base class
   ```cpp
   template<typename T>
   class MyCustomKernel final : public Kernel {
   public:
     OF_DISALLOW_COPY_AND_MOVE(MyCustomKernel);
     MyCustomKernel() = default;
     ~MyCustomKernel() = default;
   
   private:
     void VirtualKernelInit(KernelContext* ctx) override;
     void ForwardDataContent(KernelContext* ctx) const override;
   };
   ```

2. **Implement Required Methods**:
   - `VirtualKernelInit`: Initialize kernel-specific data
   - `ForwardDataContent`: Implement the actual computation

3. **Register the Kernel**: Use registration macros to associate your kernel with operators, device types, and data types
   ```cpp
   ADD_CPU_DEFAULT_KERNEL_CREATOR(OperatorConf::kMyCustomOpConf, MyCustomKernel, 
                                  ARITHMETIC_DATA_TYPE_SEQ);
   ```

Key considerations:

- **Memory Management**: Be careful with device memory operations
- **Performance**: Optimize computational operations for the target device
- **Extensibility**: Support multiple data types using templates
- **Error Handling**: Check for valid inputs and handle edge cases

Sources:
- [oneflow/core/kernel/kernel.h:68-146](oneflow/core/kernel/kernel.h:68-146)
- [oneflow/core/kernel/boxing_kernel.cpp:198-240](oneflow/core/kernel/boxing_kernel.cpp:198-240)

## Conclusion

Kernels are the fundamental computational units in OneFlow that implement operators on specific devices. They bridge the gap between the logical computation defined by operators and the actual execution on hardware.

The kernel system in OneFlow is designed to be:

1. **Extensible**: New kernels can be easily added for new operations and devices
2. **Type-Safe**: Templates and registration macros ensure type safety
3. **Performance-Oriented**: Device-specific optimizations can be implemented
4. **Memory-Efficient**: Careful memory management across different devices

Understanding the kernel system is essential for extending OneFlow with custom operations or optimizing existing ones for specific hardware.

---

# Page: Neural Networks

# Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/graph.rst](docs/source/graph.rst)
- [docs/source/nn.functional.rst](docs/source/nn.functional.rst)
- [docs/source/nn.rst](docs/source/nn.rst)
- [oneflow/api/python/framework/nn_graph.cpp](oneflow/api/python/framework/nn_graph.cpp)
- [oneflow/core/autograd/gradient_funcs/activation.cpp](oneflow/core/autograd/gradient_funcs/activation.cpp)
- [oneflow/core/common/env_var/debug_mode.h](oneflow/core/common/env_var/debug_mode.h)
- [oneflow/core/framework/nn_graph.cpp](oneflow/core/framework/nn_graph.cpp)
- [oneflow/core/framework/nn_graph.h](oneflow/core/framework/nn_graph.h)
- [oneflow/core/framework/nn_graph_if.h](oneflow/core/framework/nn_graph_if.h)
- [oneflow/core/functional/impl/activation_functor.cpp](oneflow/core/functional/impl/activation_functor.cpp)
- [oneflow/core/graph/plan_task_graph.cpp](oneflow/core/graph/plan_task_graph.cpp)
- [oneflow/core/graph/plan_task_graph.h](oneflow/core/graph/plan_task_graph.h)
- [oneflow/core/graph/straighten_nodes.cpp](oneflow/core/graph/straighten_nodes.cpp)
- [oneflow/core/graph/straighten_nodes.h](oneflow/core/graph/straighten_nodes.h)
- [oneflow/core/graph/stream_id.cpp](oneflow/core/graph/stream_id.cpp)
- [oneflow/core/graph/task_id.cpp](oneflow/core/graph/task_id.cpp)
- [oneflow/core/job/intra_job_mem_sharing_util.cpp](oneflow/core/job/intra_job_mem_sharing_util.cpp)
- [oneflow/core/job/intra_job_mem_sharing_util.h](oneflow/core/job/intra_job_mem_sharing_util.h)
- [oneflow/core/job/plan_util.cpp](oneflow/core/job/plan_util.cpp)
- [oneflow/core/job/plan_util.h](oneflow/core/job/plan_util.h)
- [oneflow/core/lazy/actor/actor.cpp](oneflow/core/lazy/actor/actor.cpp)
- [oneflow/core/lazy/actor/actor.h](oneflow/core/lazy/actor/actor.h)
- [oneflow/core/lazy/actor/actor_message.h](oneflow/core/lazy/actor/actor_message.h)
- [oneflow/core/lazy/actor/actor_message_bus.cpp](oneflow/core/lazy/actor/actor_message_bus.cpp)
- [oneflow/core/lazy/actor/actor_message_bus.h](oneflow/core/lazy/actor/actor_message_bus.h)
- [oneflow/core/lazy/actor/light_actor.cpp](oneflow/core/lazy/actor/light_actor.cpp)
- [oneflow/core/lazy/actor/register_slot.cpp](oneflow/core/lazy/actor/register_slot.cpp)
- [oneflow/core/lazy/actor/register_slot.h](oneflow/core/lazy/actor/register_slot.h)
- [oneflow/core/lazy/actor/repeat_actor.cpp](oneflow/core/lazy/actor/repeat_actor.cpp)
- [oneflow/core/vm/lazy_job_instruction_policy.h](oneflow/core/vm/lazy_job_instruction_policy.h)
- [oneflow/user/kernels/activation_kernels.cpp](oneflow/user/kernels/activation_kernels.cpp)
- [python/oneflow/_dynamo/__init__.py](python/oneflow/_dynamo/__init__.py)
- [python/oneflow/amp/__init__.py](python/oneflow/amp/__init__.py)
- [python/oneflow/amp/grad_scaler.py](python/oneflow/amp/grad_scaler.py)
- [python/oneflow/boxing/nccl/__init__.py](python/oneflow/boxing/nccl/__init__.py)
- [python/oneflow/framework/args_tree.py](python/oneflow/framework/args_tree.py)
- [python/oneflow/framework/docstr/activation.py](python/oneflow/framework/docstr/activation.py)
- [python/oneflow/framework/docstr/distance.py](python/oneflow/framework/docstr/distance.py)
- [python/oneflow/framework/docstr/loss.py](python/oneflow/framework/docstr/loss.py)
- [python/oneflow/framework/graph_build_util.py](python/oneflow/framework/graph_build_util.py)
- [python/oneflow/nn/__init__.py](python/oneflow/nn/__init__.py)
- [python/oneflow/nn/functional/__init__.py](python/oneflow/nn/functional/__init__.py)
- [python/oneflow/nn/graph/cache.py](python/oneflow/nn/graph/cache.py)
- [python/oneflow/nn/graph/graph.py](python/oneflow/nn/graph/graph.py)
- [python/oneflow/nn/graph/graph_config.py](python/oneflow/nn/graph/graph_config.py)
- [python/oneflow/nn/graph/util.py](python/oneflow/nn/graph/util.py)
- [python/oneflow/nn/modules/activation.py](python/oneflow/nn/modules/activation.py)
- [python/oneflow/nn/modules/distance.py](python/oneflow/nn/modules/distance.py)
- [python/oneflow/nn/modules/instancenorm.py](python/oneflow/nn/modules/instancenorm.py)
- [python/oneflow/nn/modules/loss.py](python/oneflow/nn/modules/loss.py)
- [python/oneflow/nn/modules/norm.py](python/oneflow/nn/modules/norm.py)
- [python/oneflow/nn/modules/normalization.py](python/oneflow/nn/modules/normalization.py)
- [python/oneflow/test/exceptions/test_cosine_similarity.py](python/oneflow/test/exceptions/test_cosine_similarity.py)
- [python/oneflow/test/expensive/test_graph_multi_graph_v2.py](python/oneflow/test/expensive/test_graph_multi_graph_v2.py)
- [python/oneflow/test/graph/test_graph_io_check.py](python/oneflow/test/graph/test_graph_io_check.py)
- [python/oneflow/test/modules/test_activation.py](python/oneflow/test/modules/test_activation.py)
- [python/oneflow/test/modules/test_cosine_similarity.py](python/oneflow/test/modules/test_cosine_similarity.py)
- [python/oneflow/test/modules/test_ddp_multi_outputs.py](python/oneflow/test/modules/test_ddp_multi_outputs.py)
- [python/oneflow/test/modules/test_global_cast.py](python/oneflow/test/modules/test_global_cast.py)
- [python/oneflow/test/modules/test_loss.py](python/oneflow/test/modules/test_loss.py)
- [python/oneflow/test/modules/test_norm.py](python/oneflow/test/modules/test_norm.py)
- [python/oneflow/test/modules/test_pairwise_distance.py](python/oneflow/test/modules/test_pairwise_distance.py)
- [python/oneflow/utils/global_view/global_utils.py](python/oneflow/utils/global_view/global_utils.py)
- [python/oneflow/utils/global_view/to_global.py](python/oneflow/utils/global_view/to_global.py)
- [python/oneflow/utils/global_view/to_local.py](python/oneflow/utils/global_view/to_local.py)

</details>



The Neural Networks system in OneFlow provides a comprehensive framework for building, training, and deploying deep learning models. This page documents the core components and functionality of OneFlow's neural network capabilities, ranging from basic building blocks to advanced features for performance optimization.

For static graph execution details, see [Neural Network Modules](#5.1) and [Static Graph Execution](#5.2). For information about optimizers and training methods, refer to the optimizer-specific documentation.

## Neural Network Architecture

OneFlow's neural network architecture follows a modular design similar to PyTorch, with the following key components:

```mermaid
graph TD
    subgraph "OneFlow Neural Networks System"
        M["nn.Module"] --> Layers["Layers"]
        M --> Activations["Activation Functions"]
        M --> Norm["Normalization Layers"]
        M --> Container["Containers"]
        M --> Loss["Loss Functions"]
        
        F["nn.functional"]
        G["nn.Graph"]
        
        G --> StaticGraph["Static Graph Execution"]
        G --> GraphConfig["Graph Configuration"]
        G --> GraphCompilation["Graph Compilation"]
        
        Layers --> Conv["Convolution Layers"]
        Layers --> Linear["Linear Layers"]
        Layers --> Pooling["Pooling Layers"]
        
        Activations --> ReLU["ReLU/PReLU/etc."]
        Activations --> Sigmoid["Sigmoid"]
        Activations --> Tanh["Tanh"]
        Activations --> GELU["GELU"]
        
        Norm --> BN["BatchNorm"]
        Norm --> LN["LayerNorm"]
        Norm --> GN["GroupNorm"]
        
        Container --> Seq["Sequential"]
        Container --> ModList["ModuleList"] 
        Container --> ModDict["ModuleDict"]
    end
```

Sources:
- [python/oneflow/nn/__init__.py:16-187]()
- [python/oneflow/nn/modules/activation.py:22-1127]()
- [docs/source/nn.rst:1-396]()

## Core Components

### Module Base Class

The `nn.Module` class serves as the foundation for all neural network components in OneFlow. It provides essential functionality for parameter management, module composition, and forward computation.

```mermaid
graph TD
    subgraph "nn.Module Architecture"
        Module["nn.Module"] --> Parameters["Parameter Management"]
        Module --> Forward["Forward Computation"]
        Module --> State["State Management"]
        Module --> Device["Device Movement"]
        Module --> Mode["Training/Eval Modes"]
        
        Parameters --> Register["register_parameter()"]
        Parameters --> GetParams["parameters()"]
        
        State --> StateDict["state_dict()"]
        State --> LoadState["load_state_dict()"]
        
        Device --> To["to(device)"]
        Device --> CPU["cpu()"]
        Device --> CUDA["cuda()"]
        
        Mode --> Train["train()"]
        Mode --> Eval["eval()"]
    end
```

Sources:
- [docs/source/nn.rst:40-78]()
- [python/oneflow/nn/__init__.py:16-187]()

### Neural Network Modules

OneFlow provides a rich set of pre-built neural network modules:

#### Layer Modules

| Module Type | Variants | Description |
|-------------|----------|-------------|
| Linear | Linear | Fully connected layer |
| Convolution | Conv1d, Conv2d, Conv3d | Convolutional layers |
| Pooling | MaxPool1d/2d/3d, AvgPool1d/2d/3d | Pooling layers |
| Recurrent | RNN, LSTM, GRU | Recurrent neural networks |
| Normalization | BatchNorm1d/2d/3d, LayerNorm, GroupNorm | Normalization layers |
| Dropout | Dropout, Dropout1d/2d/3d | Regularization layers |

Sources:
- [python/oneflow/nn/__init__.py:69-77]()
- [python/oneflow/nn/__init__.py:101-154]()
- [python/oneflow/nn/__init__.py:104-154]()
- [docs/source/nn.rst:83-123]()

#### Activation Functions

OneFlow implements numerous activation functions as modules:

| Activation | Description |
|------------|-------------|
| ReLU, ReLU6 | Rectified Linear Unit |
| PReLU | Parametric ReLU |
| LeakyReLU | Leaky Rectified Linear Unit |
| Sigmoid | Sigmoid activation |
| Tanh | Hyperbolic tangent |
| GELU | Gaussian Error Linear Unit |
| SiLU | Sigmoid Linear Unit |
| Softmax | Softmax activation |
| Hardtanh | Hard tanh activation |
| ELU, CELU | Exponential Linear Unit variants |

Sources:
- [python/oneflow/nn/modules/activation.py:22-1127]()
- [python/oneflow/nn/__init__.py:18-46]()
- [docs/source/nn.rst:141-173]()

#### Container Modules

For organizing multiple modules:

```python
# Sequential container
model = flow.nn.Sequential(
    flow.nn.Conv2d(1, 20, 5),
    flow.nn.ReLU(),
    flow.nn.Conv2d(20, 64, 5),
    flow.nn.ReLU()
)

# ModuleList container
layers = flow.nn.ModuleList([flow.nn.Linear(10, 20), flow.nn.Linear(20, 30)])

# ModuleDict container
modules = flow.nn.ModuleDict({
    'conv': flow.nn.Conv2d(10, 20, 3),
    'pool': flow.nn.MaxPool2d(2)
})
```

Sources:
- [python/oneflow/nn/__init__.py:62-68]()
- [docs/source/nn.rst:24-39]()

### Functional API

The `nn.functional` module provides function-based alternatives to module operations:

```python
import oneflow as flow
import oneflow.nn.functional as F

# Module-based approach
relu_module = flow.nn.ReLU()
output1 = relu_module(input_tensor)

# Functional approach
output2 = F.relu(input_tensor)
```

The functional API is useful for operations without learnable parameters or when you need more flexible control over the operation.

Sources:
- [python/oneflow/nn/functional/__init__.py:1-95]()
- [docs/source/nn.functional.rst:1-98]()

## Static Graph Execution with nn.Graph

A key feature of OneFlow is its support for static graph execution through the `nn.Graph` class. Static graphs can provide significant performance benefits through compilation optimizations.

### Basic Usage

To define and use a static graph:

```python
import oneflow as flow

class MyGraph(flow.nn.Graph):
    def __init__(self):
        super().__init__()
        self.linear = flow.nn.Linear(3, 8)
        
    def build(self, x):
        return self.linear(x)

# Create and use the graph
graph = MyGraph()
input_tensor = flow.randn(4, 3)
output = graph(input_tensor)
```

When first called, the graph compiles the model into an optimized execution plan. Subsequent calls reuse this plan for faster execution.

Sources:
- [python/oneflow/nn/graph/graph.py:65-107]()
- [python/oneflow/nn/graph/graph.py:211-256]()

### Graph Compilation and Execution

```mermaid
graph TD
    subgraph "nn.Graph Lifecycle"
        Init["1. Initialize Graph"] --> FirstCall["2. First Call to Graph"]
        FirstCall --> Compile["3. Compile Graph"]
        Compile --> Execute["4. Execute Graph"]
        Execute --> SubsequentCalls["5. Subsequent Calls"]
        SubsequentCalls --> DirectExecution["6. Direct Execution"]
        
        subgraph "Compilation Process"
            Build["build() Traces Computation"] --> ForwardTracing["Forward Pass Tracing"]
            ForwardTracing --> BackwardTracing["Backward Pass Tracing"]
            BackwardTracing --> OptimizationPasses["Optimization Passes"]
            OptimizationPasses --> PlanGeneration["Execution Plan Generation"]
        end
        
        Compile --- Build
    end
```

The first time a graph is called:
1. It traces the computation defined in the `build()` method
2. Creates an internal representation (JobProto)
3. Applies optimizations such as operator fusion
4. Generates an execution plan (PlanProto)
5. Initializes the runtime for execution

Sources:
- [python/oneflow/nn/graph/graph.py:278-287]()
- [python/oneflow/nn/graph/graph.py:846-879]()
- [oneflow/core/framework/nn_graph.cpp:102-105]()

### Graph Configuration

The `GraphConfig` class allows customization of graph execution behavior:

```python
class TrainingGraph(flow.nn.Graph):
    def __init__(self):
        super().__init__()
        self.model = MyModel()
        
        # Configure graph behavior
        self.config.enable_amp(True)  # Enable mixed precision training
        self.config.allow_fuse_model_update_ops(True)  # Enable operator fusion
        self.config.set_gradient_accumulation_steps(4)  # Gradient accumulation
        
        # Add optimizer for training
        self.add_optimizer(flow.optim.SGD(self.model.parameters(), lr=0.01))
    
    def build(self, x, target):
        y = self.model(x)
        loss = flow.nn.functional.mse_loss(y, target)
        loss.backward()  # Automatic differentiation
        return loss
```

Sources:
- [python/oneflow/nn/graph/graph_config.py:26-50]()
- [python/oneflow/nn/graph/graph.py:288-381]()

## Training Neural Networks

OneFlow provides all necessary components for training neural networks, including loss functions, optimizers, and automatic differentiation.

### Loss Functions

Loss functions compute the difference between predictions and targets:

| Loss Function | Use Case |
|---------------|----------|
| CrossEntropyLoss | Classification problems |
| MSELoss | Regression problems |
| L1Loss | Regression with less sensitivity to outliers |
| BCELoss | Binary classification |
| SmoothL1Loss | Regression with robustness to outliers |
| KLDivLoss | Distribution matching |

Example usage:

```python
# Classification loss
loss_fn = flow.nn.CrossEntropyLoss()
loss = loss_fn(logits, labels)

# Regression loss
mse_loss = flow.nn.MSELoss()
loss = mse_loss(predictions, targets)
```

Sources:
- [python/oneflow/nn/modules/loss.py:24-1134]()
- [docs/source/nn.rst:268-288]()

### Training with Static Graph

The `nn.Graph` class streamlines the training process by integrating model, loss function, and optimizer:

```python
class TrainingGraph(flow.nn.Graph):
    def __init__(self):
        super().__init__()
        self.model = MyModel()
        self.loss_fn = flow.nn.CrossEntropyLoss()
        
        # Add optimizer to graph
        self.add_optimizer(flow.optim.SGD(self.model.parameters(), lr=0.01))
    
    def build(self, x, labels):
        logits = self.model(x)
        loss = self.loss_fn(logits, labels)
        loss.backward()  # Graph automatically applies gradients
        return loss

# Training loop
graph = TrainingGraph()
for epoch in range(num_epochs):
    for x, y in data_loader:
        loss = graph(x, y)  # Forward, backward and optimization in one call
```

The `add_optimizer()` method integrates the optimizer with the graph, automatically handling gradient computation, parameter updates, and zero_grad operations.

Sources:
- [python/oneflow/nn/graph/graph.py:288-381]()
- [python/oneflow/nn/graph/graph.py:211-256]()

## Advanced Features

### Performance Optimization

OneFlow's neural network system includes various performance optimizations:

1. **Automatic Mixed Precision (AMP)**:
   ```python
   graph.config.enable_amp(True)  # Enable mixed precision training
   ```

2. **ZeRO Redundancy Optimizer**:
   ```python
   graph.config.enable_zero(True, stage=2)  # Enable ZeRO optimization
   ```

3. **Operator Fusion**:
   ```python
   graph.config.allow_fuse_model_update_ops(True)
   graph.config.allow_fuse_add_to_output(True)
   ```

4. **Memory Optimization**:
   ```python
   graph.config.enable_straighten_algorithm("MemoryFirst")  # Optimize memory usage
   ```

Sources:
- [python/oneflow/nn/graph/graph_config.py:50-297]()
- [oneflow/core/job/intra_job_mem_sharing_util.cpp:33-337]()
- [oneflow/core/graph/straighten_nodes.cpp:1-85]()

### Graph Debugging

OneFlow provides tools for debugging static graphs:

```python
graph = MyGraph()
graph.debug(v_level=2)  # Set verbose debug level
```

Debug levels:
- Level 0: Print warnings and graph building stages
- Level 1: Additionally print module building info
- Level 2: Additionally print operation info
- Level 3: Print detailed operation info

Sources:
- [python/oneflow/nn/graph/graph.py:481-564]()

## Integration with Other Components

The neural network system integrates with other OneFlow components:

1. **Device Placement**: Models can be moved between devices
   ```python
   model = MyModel()
   model.to("cuda")  # Move to GPU
   model.to("cpu")   # Move to CPU
   ```

2. **Distributed Training**: Models can be wrapped for distributed training
   ```python
   model = MyModel()
   dist_model = flow.nn.parallel.DistributedDataParallel(model)
   ```

3. **Gradient Scaler**: For mixed precision training
   ```python
   scaler = flow.amp.GradScaler()
   graph.set_grad_scaler(scaler)
   ```

Sources:
- [docs/source/nn.rst:303-312]()
- [python/oneflow/nn/graph/graph.py:377-380]()

## Implementation Details

### Internal Architecture

```mermaid
graph TD
    subgraph "Neural Network Implementation"
        PyAPI["Python API Layer"] --> CppImpl["C++ Implementation"]
        
        PyAPI --> ModuleClass["nn.Module Class"]
        PyAPI --> GraphClass["nn.Graph Class"]
        PyAPI --> FunctionalAPI["nn.functional API"]
        
        CppImpl --> TensorOps["Tensor Operations"]
        CppImpl --> Autograd["Autograd System"]
        CppImpl --> NNGraph["NNGraph C++ Class"]
        CppImpl --> OpKernels["Operator Kernels"]
        
        NNGraph --> JobProto["Job Protocol Buffer"]
        NNGraph --> PlanProto["Plan Protocol Buffer"]
        NNGraph --> Runtime["Execution Runtime"]
        
        OpKernels --> GPU["GPU Kernels"]
        OpKernels --> CPU["CPU Kernels"]
    end
```

Sources:
- [oneflow/core/framework/nn_graph.h:34-57]()
- [oneflow/core/framework/nn_graph.cpp:1-102]()
- [python/oneflow/nn/graph/graph.py:65-107]()

### Memory Management

The neural network system employs sophisticated memory management techniques:

1. **Memory Block Sharing**: Reusing memory across operators
2. **Memory Block Compression**: Optimizing memory layout
3. **Memory Chain Management**: Grouping related memory operations
4. **Inplace Operations**: Updating tensors in-place when possible

Sources:
- [oneflow/core/job/intra_job_mem_sharing_util.cpp:76-337]()
- [oneflow/core/job/plan_util.cpp:344-473]()

### Kernel Execution

The neural network operations are executed through optimized kernels:

1. **Activation Kernels**: Implementing activation functions
2. **Layer Kernels**: Implementing layer operations
3. **Normalization Kernels**: Implementing normalization operations
4. **Loss Kernels**: Implementing loss functions

Sources:
- [oneflow/core/functional/impl/activation_functor.cpp:44-569]()
- [oneflow/user/kernels/activation_kernels.cpp:1-64]()

## Summary

OneFlow's Neural Networks system provides a comprehensive framework for building, training, and deploying deep learning models. It combines ease of use with performance optimization capabilities through its static graph execution system.

Key strengths include:
- A familiar module-based API similar to PyTorch
- Comprehensive set of pre-built neural network components
- Static graph execution for performance optimization
- Advanced memory management for efficient resource usage
- Seamless integration with other OneFlow components

This system allows researchers and developers to create complex neural network architectures while leveraging OneFlow's performance advantages.

---

# Page: Neural Network Modules

# Neural Network Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/nn.functional.rst](docs/source/nn.functional.rst)
- [docs/source/nn.rst](docs/source/nn.rst)
- [oneflow/core/autograd/gradient_funcs/activation.cpp](oneflow/core/autograd/gradient_funcs/activation.cpp)
- [oneflow/core/functional/impl/activation_functor.cpp](oneflow/core/functional/impl/activation_functor.cpp)
- [oneflow/user/kernels/activation_kernels.cpp](oneflow/user/kernels/activation_kernels.cpp)
- [python/oneflow/framework/docstr/activation.py](python/oneflow/framework/docstr/activation.py)
- [python/oneflow/framework/docstr/distance.py](python/oneflow/framework/docstr/distance.py)
- [python/oneflow/framework/docstr/loss.py](python/oneflow/framework/docstr/loss.py)
- [python/oneflow/nn/__init__.py](python/oneflow/nn/__init__.py)
- [python/oneflow/nn/functional/__init__.py](python/oneflow/nn/functional/__init__.py)
- [python/oneflow/nn/modules/activation.py](python/oneflow/nn/modules/activation.py)
- [python/oneflow/nn/modules/distance.py](python/oneflow/nn/modules/distance.py)
- [python/oneflow/nn/modules/instancenorm.py](python/oneflow/nn/modules/instancenorm.py)
- [python/oneflow/nn/modules/loss.py](python/oneflow/nn/modules/loss.py)
- [python/oneflow/nn/modules/norm.py](python/oneflow/nn/modules/norm.py)
- [python/oneflow/nn/modules/normalization.py](python/oneflow/nn/modules/normalization.py)
- [python/oneflow/test/exceptions/test_cosine_similarity.py](python/oneflow/test/exceptions/test_cosine_similarity.py)
- [python/oneflow/test/modules/test_activation.py](python/oneflow/test/modules/test_activation.py)
- [python/oneflow/test/modules/test_cosine_similarity.py](python/oneflow/test/modules/test_cosine_similarity.py)
- [python/oneflow/test/modules/test_loss.py](python/oneflow/test/modules/test_loss.py)
- [python/oneflow/test/modules/test_norm.py](python/oneflow/test/modules/test_norm.py)
- [python/oneflow/test/modules/test_pairwise_distance.py](python/oneflow/test/modules/test_pairwise_distance.py)

</details>



## Purpose and Scope

This document describes OneFlow's neural network modules, which provide a comprehensive collection of building blocks for constructing neural networks. Similar to PyTorch's `nn` module, OneFlow's neural network API offers a familiar interface for deep learning practitioners while leveraging OneFlow's distributed execution capabilities.

This page covers:
- The architecture of the nn module system
- Available module types (activations, normalization layers, loss functions, etc.)
- The relationship between module-based and functional APIs
- Implementation details

For information about static graph execution and optimization using nn.Graph, see [Static Graph Execution](#5.2).

## Architecture Overview

### Module System Organization

The neural network module system in OneFlow is organized in a hierarchical structure:

```mermaid
graph TD
    subgraph "OneFlow Neural Network API"
        Module["nn.Module<br>Base Class"]
        
        Containers["Container Modules"]
        ActivationModules["Activation Modules"]
        NormModules["Normalization Modules"]
        LossModules["Loss Functions"]
        ConvModules["Convolution Layers"]
        PoolModules["Pooling Layers"]
        LinearModules["Linear Layers"]
        DistanceModules["Distance Functions"]
        
        Module --> Containers
        Module --> ActivationModules
        Module --> NormModules
        Module --> LossModules
        Module --> ConvModules
        Module --> PoolModules
        Module --> LinearModules
        Module --> DistanceModules
        
        Containers --> Seq["nn.Sequential"]
        Containers --> ML["nn.ModuleList"]
        Containers --> MD["nn.ModuleDict"]
        
        ActivationModules --> ReLU["nn.ReLU"]
        ActivationModules --> Sigmoid["nn.Sigmoid"]
        ActivationModules --> GELU["nn.GELU"]
        ActivationModules --> Tanh["nn.Tanh"]
        
        NormModules --> BN["nn.BatchNormNd"]
        NormModules --> LN["nn.LayerNorm"]
        NormModules --> GN["nn.GroupNorm"]
        
        LossModules --> CE["nn.CrossEntropyLoss"]
        LossModules --> MSE["nn.MSELoss"]
        LossModules --> BCE["nn.BCELoss"]
        
        ConvModules --> Conv["nn.ConvNd"]
        PoolModules --> Pool["nn.MaxPoolNd/AvgPoolNd"]
        LinearModules --> Linear["nn.Linear"]
        DistanceModules --> CS["nn.CosineSimilarity"]
    end
    
    subgraph "Functional API"
        F["nn.functional"]
        F_Act["Activation Functions"]
        F_Conv["Convolution Functions"]
        F_Norm["Normalization Functions"]
        F_Loss["Loss Functions"]
        
        F --> F_Act
        F --> F_Conv
        F --> F_Norm
        F --> F_Loss
    end
    
    Module -.-> F
```

Sources: [python/oneflow/nn/__init__.py:16-186](python/oneflow/nn/__init__.py:16-186), [python/oneflow/nn/functional/__init__.py:16-95](python/oneflow/nn/functional/__init__.py:16-95)

### Implementation Architecture

The neural network module system spans both Python and C++ layers:

```mermaid
graph TD
    subgraph "Python Layer"
        PyModule["nn.Module Base Class"]
        PyImplementations["Module Implementations<br>(ReLU, Linear, etc.)"]
        PyFunctional["nn.functional API"]
    end
    
    subgraph "C++ Layer"
        CBinding["OneFlow C++ Bindings<br>(flow._C)"]
        Operators["C++ Operators"]
        Kernels["Device Kernels<br>(CPU/CUDA)"]
        AutogradEngine["Autograd Engine"]
    end
    
    PyModule --> PyImplementations
    PyImplementations --> PyFunctional
    PyFunctional --> CBinding
    CBinding --> Operators
    Operators --> Kernels
    Operators --> AutogradEngine
    AutogradEngine --> Kernels
```

Sources: [oneflow/core/functional/impl/activation_functor.cpp:42-774](oneflow/core/functional/impl/activation_functor.cpp:42-774), [oneflow/user/kernels/activation_kernels.cpp:22-158](oneflow/user/kernels/activation_kernels.cpp:22-158), [oneflow/core/autograd/gradient_funcs/activation.cpp:27-154](oneflow/core/autograd/gradient_funcs/activation.cpp:27-154)

## nn.Module Base Class

The `Module` class is the foundation of all neural network components in OneFlow. It provides essential functionality:

- **Parameter management**: Automatic registration and tracking of learnable parameters
- **Buffer management**: Handling non-learnable persistent states (e.g., BatchNorm running statistics)
- **Device placement**: Methods to move modules between devices (CPU/GPU)
- **Training mode**: Toggling between training and evaluation modes
- **Module composition**: Building complex networks by combining modules

All specific module types inherit from this base class and implement their own forward methods.

## Core Module Types

### Activation Functions

Activation functions apply non-linear transformations to inputs. OneFlow provides a wide range of activation modules:

| Activation | Formula | Description |
|------------|---------|-------------|
| ReLU | max(0, x) | Rectified Linear Unit |
| Sigmoid | 1/(1+e^(-x)) | Logistic sigmoid function |
| Tanh | (e^x-e^(-x))/(e^x+e^(-x)) | Hyperbolic tangent |
| GELU | x*Φ(x) | Gaussian Error Linear Unit |
| LeakyReLU | max(0,x) + α*min(0,x) | Leaky Rectified Linear Unit |
| ELU | x if x>0 else α*(e^x-1) | Exponential Linear Unit |
| Softmax | e^(x_i)/∑e^(x_j) | Normalized exponential function |
| Mish | x*tanh(softplus(x)) | Self-regularized non-monotonic function |

Example implementation of ReLU module:

```python
class ReLU(Module):
    def __init__(self, inplace: bool = False):
        super().__init__()
        self.inplace = inplace

    def forward(self, x):
        return flow._C.relu(x, self.inplace)
```

Sources: [python/oneflow/nn/modules/activation.py:84-121](python/oneflow/nn/modules/activation.py:84-121), [python/oneflow/framework/docstr/activation.py:49-71](python/oneflow/framework/docstr/activation.py:49-71)

### Normalization Layers

Normalization layers help stabilize training by normalizing activations:

| Layer | Normalization Dimension | Description |
|-------|-------------------------|-------------|
| BatchNorm | Over batch dimension | Normalizes across the batch |
| LayerNorm | Over feature dimensions | Normalizes across the features |
| GroupNorm | Over groups of channels | Middle ground between BatchNorm and LayerNorm |
| InstanceNorm | Per instance | Normalizes each instance in a batch separately |

Example implementation of LayerNorm:

```python
def layer_norm(input, normalized_shape, weight=None, bias=None, eps=1e-05):
    begin_norm_axis = len(input.shape) - len(normalized_shape)
    begin_params_axis = len(input.shape) - len(normalized_shape)
    
    elementwise_affine = True if (weight is not None and bias is not None) else False
    
    if elementwise_affine:
        res = flow._C.layer_norm_affine(
            input, weight, bias,
            begin_norm_axis=begin_norm_axis,
            begin_params_axis=begin_params_axis,
            epsilon=eps,
        )
    else:
        res = flow._C.layer_norm(
            input,
            begin_norm_axis=begin_norm_axis,
            begin_params_axis=begin_params_axis,
            epsilon=eps,
        )
    return res
```

Sources: [python/oneflow/nn/modules/normalization.py:167-227](python/oneflow/nn/modules/normalization.py:167-227)

### Loss Functions

Loss functions compute the error signal for training:

| Loss Function | Description |
|---------------|-------------|
| CrossEntropyLoss | Combines LogSoftmax and NLLLoss |
| BCELoss | Binary Cross Entropy |
| MSELoss | Mean Squared Error |
| L1Loss | Mean Absolute Error |
| SmoothL1Loss | Smooth version of L1 for regression |
| NLLLoss | Negative Log Likelihood |

Example implementation of CrossEntropyLoss:

```python
class CrossEntropyLoss(_WeightedLoss):
    def __init__(
        self,
        weight: Optional[Tensor] = None,
        ignore_index: int = -100,
        reduction: str = "mean",
        label_smoothing: float = 0.0,
    ) -> None:
        super(CrossEntropyLoss, self).__init__(weight, reduction)
        self.ignore_index = ignore_index
        self.label_smoothing = label_smoothing
        
    def forward(self, input, target):
        return flow._C.cross_entropy(
            input, target, self.weight, self.ignore_index, 
            self.reduction, self.label_smoothing,
        )
```

Sources: [python/oneflow/nn/modules/loss.py:101-234](python/oneflow/nn/modules/loss.py:101-234)

### Container Modules

Container modules help organize neural network architectures:

| Container | Description |
|-----------|-------------|
| Sequential | Applies modules in sequence |
| ModuleList | Holds submodules in a list |
| ModuleDict | Holds submodules in a dictionary |

### Linear Layers

Linear layers perform linear transformations:

```python
# Linear layer: y = xW^T + b
class Linear(Module):
    def __init__(self, in_features, out_features, bias=True):
        super().__init__()
        self.weight = Parameter(flow.Tensor(out_features, in_features))
        if bias:
            self.bias = Parameter(flow.Tensor(out_features))
        
    def forward(self, x):
        return flow.nn.functional.linear(x, self.weight, self.bias)
```

### Convolution Layers

Convolution layers apply convolution operations:

| Layer | Dimensions | Description |
|-------|------------|-------------|
| Conv1d | 1D | One-dimensional convolution |
| Conv2d | 2D | Two-dimensional convolution |
| Conv3d | 3D | Three-dimensional convolution |
| ConvTranspose1d | 1D | Transposed convolution (1D) |
| ConvTranspose2d | 2D | Transposed convolution (2D) |
| ConvTranspose3d | 3D | Transposed convolution (3D) |

### Distance Functions

Distance functions compute similarity or distance between tensors:

```python
class CosineSimilarity(Module):
    def __init__(self, dim: int = 1, eps: float = 1e-8) -> None:
        super().__init__()
        self.dim = dim
        self.eps = eps

    def forward(self, x1, x2):
        return flow._C.cosine_similarity(x1, x2, self.dim, self.eps)
```

Sources: [python/oneflow/nn/modules/distance.py:23-54](python/oneflow/nn/modules/distance.py:23-54), [python/oneflow/framework/docstr/distance.py:20-51](python/oneflow/framework/docstr/distance.py:20-51)

## Functional API vs Module-based API

OneFlow provides two interfaces for neural network operations:

### Module-based API

```python
import oneflow as flow

# Create a module instance
relu = flow.nn.ReLU()

# Apply the module to input
output = relu(input)
```

### Functional API

```python
import oneflow as flow
import oneflow.nn.functional as F

# Apply the function directly
output = F.relu(input)
```

Key differences:

1. **State Management**: Modules maintain learnable parameters and buffers; functional API is stateless
2. **Training Mode**: Modules have training/evaluation modes that affect behavior
3. **Integration**: Modules integrate with larger models through proper registration
4. **Usage Pattern**: Modules are better for model definition; functional API is better for operations inside forward methods

Sources: [python/oneflow/nn/functional/__init__.py:16-95](python/oneflow/nn/functional/__init__.py:16-95), [docs/source/nn.functional.rst:1-182](docs/source/nn.functional.rst:1-182)

## Implementation Details

The implementation of neural network modules follows a layered architecture:

1. **Python Layer**: Provides user-friendly API with module classes and functional interfaces
2. **C++ Bindings**: Connect Python code to C++ implementation via `flow._C`
3. **Operator System**: Defines and registers operations
4. **Kernel System**: Provides device-specific implementations (CPU/CUDA)
5. **Autograd System**: Handles automatic differentiation for training

Example flow for an activation function like ReLU:

```mermaid
graph LR
    subgraph "Python API"
        PyModule["nn.ReLU"]
        PyFunc["nn.functional.relu"]
    end
    
    subgraph "C++ Implementation"
        CppBind["flow._C.relu"]
        ReluOp["ReluOperator"]
        ReluKernel["ReluKernel<br>(CPU/CUDA)"]
        ReluGrad["ReluGradFunctor"]
    end
    
    PyModule --> PyFunc
    PyFunc --> CppBind
    CppBind --> ReluOp
    ReluOp --> ReluKernel
    ReluOp -.-> ReluGrad
    ReluGrad --> ReluKernel
```

The activation functions are implemented in C++ with:

1. **Operator Registration**: Defines the operation signature and properties
2. **Kernel Implementation**: Provides device-specific computation code
3. **Gradient Registration**: Defines gradient computation for backpropagation

Sources: [oneflow/core/functional/impl/activation_functor.cpp:42-174](oneflow/core/functional/impl/activation_functor.cpp:42-174), [oneflow/user/kernels/activation_kernels.cpp:22-158](oneflow/user/kernels/activation_kernels.cpp:22-158), [oneflow/core/autograd/gradient_funcs/activation.cpp:27-154](oneflow/core/autograd/gradient_funcs/activation.cpp:27-154)

## Practical Usage

### Creating a Simple Neural Network

```python
import oneflow as flow
import oneflow.nn as nn

class SimpleNet(nn.Module):
    def __init__(self, input_size, hidden_size, output_size):
        super().__init__()
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(hidden_size, output_size)
        self.softmax = nn.Softmax(dim=1)
        
    def forward(self, x):
        x = self.fc1(x)
        x = self.relu(x)
        x = self.fc2(x)
        x = self.softmax(x)
        return x

# Create model instance
model = SimpleNet(784, 256, 10)

# Define loss function
criterion = nn.CrossEntropyLoss()

# Define optimizer
optimizer = flow.optim.SGD(model.parameters(), lr=0.01)

# Training loop
for inputs, targets in data_loader:
    # Forward pass
    outputs = model(inputs)
    loss = criterion(outputs, targets)
    
    # Backward pass and optimization
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
```

### Using Container Modules

```python
# Sequential container: modules applied in sequence
model = nn.Sequential(
    nn.Linear(784, 256),
    nn.ReLU(),
    nn.Linear(256, 10),
    nn.Softmax(dim=1)
)

# ModuleList container: holds modules in a list
layers = nn.ModuleList([
    nn.Linear(784, 256),
    nn.Linear(256, 10)
])

# ModuleDict container: holds named modules in a dictionary
components = nn.ModuleDict({
    'feature_extractor': nn.Linear(784, 256),
    'classifier': nn.Linear(256, 10)
})
```

## Summary

OneFlow's neural network module system provides a comprehensive set of building blocks for constructing and training neural networks. With both module-based and functional APIs, it offers flexibility while maintaining a familiar interface for deep learning practitioners. The system is built on a layered architecture that leverages efficient C++ operations and automatic differentiation for training.

---

# Page: Static Graph Execution

# Static Graph Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/graph.rst](docs/source/graph.rst)
- [oneflow/api/python/framework/nn_graph.cpp](oneflow/api/python/framework/nn_graph.cpp)
- [oneflow/core/common/env_var/debug_mode.h](oneflow/core/common/env_var/debug_mode.h)
- [oneflow/core/framework/nn_graph.cpp](oneflow/core/framework/nn_graph.cpp)
- [oneflow/core/framework/nn_graph.h](oneflow/core/framework/nn_graph.h)
- [oneflow/core/framework/nn_graph_if.h](oneflow/core/framework/nn_graph_if.h)
- [oneflow/core/graph/plan_task_graph.cpp](oneflow/core/graph/plan_task_graph.cpp)
- [oneflow/core/graph/plan_task_graph.h](oneflow/core/graph/plan_task_graph.h)
- [oneflow/core/graph/straighten_nodes.cpp](oneflow/core/graph/straighten_nodes.cpp)
- [oneflow/core/graph/straighten_nodes.h](oneflow/core/graph/straighten_nodes.h)
- [oneflow/core/graph/stream_id.cpp](oneflow/core/graph/stream_id.cpp)
- [oneflow/core/graph/task_id.cpp](oneflow/core/graph/task_id.cpp)
- [oneflow/core/job/intra_job_mem_sharing_util.cpp](oneflow/core/job/intra_job_mem_sharing_util.cpp)
- [oneflow/core/job/intra_job_mem_sharing_util.h](oneflow/core/job/intra_job_mem_sharing_util.h)
- [oneflow/core/job/plan_util.cpp](oneflow/core/job/plan_util.cpp)
- [oneflow/core/job/plan_util.h](oneflow/core/job/plan_util.h)
- [oneflow/core/lazy/actor/actor.cpp](oneflow/core/lazy/actor/actor.cpp)
- [oneflow/core/lazy/actor/actor.h](oneflow/core/lazy/actor/actor.h)
- [oneflow/core/lazy/actor/actor_message.h](oneflow/core/lazy/actor/actor_message.h)
- [oneflow/core/lazy/actor/actor_message_bus.cpp](oneflow/core/lazy/actor/actor_message_bus.cpp)
- [oneflow/core/lazy/actor/actor_message_bus.h](oneflow/core/lazy/actor/actor_message_bus.h)
- [oneflow/core/lazy/actor/light_actor.cpp](oneflow/core/lazy/actor/light_actor.cpp)
- [oneflow/core/lazy/actor/register_slot.cpp](oneflow/core/lazy/actor/register_slot.cpp)
- [oneflow/core/lazy/actor/register_slot.h](oneflow/core/lazy/actor/register_slot.h)
- [oneflow/core/lazy/actor/repeat_actor.cpp](oneflow/core/lazy/actor/repeat_actor.cpp)
- [oneflow/core/vm/lazy_job_instruction_policy.h](oneflow/core/vm/lazy_job_instruction_policy.h)
- [python/oneflow/_dynamo/__init__.py](python/oneflow/_dynamo/__init__.py)
- [python/oneflow/amp/__init__.py](python/oneflow/amp/__init__.py)
- [python/oneflow/amp/grad_scaler.py](python/oneflow/amp/grad_scaler.py)
- [python/oneflow/boxing/nccl/__init__.py](python/oneflow/boxing/nccl/__init__.py)
- [python/oneflow/framework/args_tree.py](python/oneflow/framework/args_tree.py)
- [python/oneflow/framework/graph_build_util.py](python/oneflow/framework/graph_build_util.py)
- [python/oneflow/nn/graph/cache.py](python/oneflow/nn/graph/cache.py)
- [python/oneflow/nn/graph/graph.py](python/oneflow/nn/graph/graph.py)
- [python/oneflow/nn/graph/graph_config.py](python/oneflow/nn/graph/graph_config.py)
- [python/oneflow/nn/graph/util.py](python/oneflow/nn/graph/util.py)
- [python/oneflow/test/expensive/test_graph_multi_graph_v2.py](python/oneflow/test/expensive/test_graph_multi_graph_v2.py)
- [python/oneflow/test/graph/test_graph_io_check.py](python/oneflow/test/graph/test_graph_io_check.py)
- [python/oneflow/test/modules/test_ddp_multi_outputs.py](python/oneflow/test/modules/test_ddp_multi_outputs.py)
- [python/oneflow/test/modules/test_global_cast.py](python/oneflow/test/modules/test_global_cast.py)
- [python/oneflow/utils/global_view/global_utils.py](python/oneflow/utils/global_view/global_utils.py)
- [python/oneflow/utils/global_view/to_global.py](python/oneflow/utils/global_view/to_global.py)
- [python/oneflow/utils/global_view/to_local.py](python/oneflow/utils/global_view/to_local.py)

</details>



Static Graph Execution in OneFlow refers to the framework's ability to compile neural network models into optimized computational graphs for efficient inference and training. Unlike eager execution (dynamic graph), where operations are executed immediately, static graphs are built once, optimized, and then executed multiple times, providing significant performance benefits.

This page explains OneFlow's static graph system, focusing on its architecture, compilation process, execution model, and optimization strategies.

## Introduction to nn.Graph

OneFlow's static graph capabilities are primarily accessed through the `nn.Graph` class. This class serves as the foundation for defining and executing neural networks in a static graph mode.

```mermaid
graph TD
    subgraph "User Code"
        UserModel["User nn.Module"]
        GraphDef["nn.Graph Subclass"]
        GraphInstance["Graph Instance"]
    end
    
    subgraph "Graph Compilation"
        Build["build() Method"]
        Compile["Graph Compilation"]
        OptimizationPhase["Optimization Phase"]
        PlanGeneration["Plan Generation"]
    end
    
    subgraph "Execution"
        RuntimeInit["Runtime Initialization"]
        PlanExecution["Plan Execution"]
        Output["Output Tensors"]
    end
    
    UserModel --> GraphDef
    GraphDef --> GraphInstance
    GraphInstance -- "First call" --> Build
    Build --> Compile
    Compile --> OptimizationPhase
    OptimizationPhase --> PlanGeneration
    PlanGeneration --> RuntimeInit
    RuntimeInit --> PlanExecution
    PlanExecution --> Output
    GraphInstance -- "Subsequent calls" --> PlanExecution
```

The key components of the `nn.Graph` system include:

1. **Graph Definition**: Users subclass `nn.Graph` and implement a `build()` method to define their computation.
2. **Compilation Process**: On first execution, the graph is compiled into an optimized execution plan.
3. **Execution**: After compilation, the plan is executed efficiently for all subsequent calls.

Sources: [python/oneflow/nn/graph/graph.py:65-107](python/oneflow/nn/graph/graph.py:65-107), [python/oneflow/nn/graph/graph.py:211-255](python/oneflow/nn/graph/graph.py:211-255)

### Basic Usage

Converting eager code to static graph mode requires minimal changes:

1. Define a subclass of `nn.Graph`
2. Add modules in the `__init__` method
3. Implement the `build()` method to define the computation
4. Instantiate the graph and call it with inputs

Here's a simple comparison showing the transition from eager to static graph mode:

```mermaid
graph LR
    subgraph "Eager Mode"
        EagerCode["
        class MyModel(nn.Module):
            def __init__(self):
                self.linear = nn.Linear(3, 8)
            
            def forward(self, x):
                return self.linear(x)
                
        model = MyModel()
        out = model(input)
        "]
    end
    
    subgraph "Static Graph Mode"
        GraphCode["
        class MyGraph(nn.Graph):
            def __init__(self):
                super().__init__()
                self.model = MyModel()
            
            def build(self, x):
                return self.model(x)
                
        graph = MyGraph()
        out = graph(input)
        "]
    end
    
    EagerCode --> GraphCode
```

Sources: [python/oneflow/nn/graph/graph.py:65-107](python/oneflow/nn/graph/graph.py:65-107), [docs/source/graph.rst:16-70](docs/source/graph.rst:16-70)

## Graph Compilation Process

When a graph is called for the first time, it undergoes a sophisticated compilation process to transform the user-defined computation into an optimized execution plan.

```mermaid
graph TD
    subgraph "Step 1: Graph Building"
        UserCode["User's build() Method"]
        TraceOps["Trace Operations"]
        BuildGraph["Build Logical Graph"]
    end
    
    subgraph "Step 2: Graph Optimization"
        JobCompleter["Job Completion"]
        MemOptimization["Memory Optimization"]
        OpFusion["Operator Fusion"]
    end
    
    subgraph "Step 3: Plan Generation"
        TaskGraphGen["Task Graph Generation"]
        MemAllocation["Memory Allocation"]
        PlanGen["Plan Generation"]
    end
    
    subgraph "Step 4: Runtime Preparation"
        RuntimeInit["Runtime Initialization"]
        BufferSetup["Buffer Setup"]
        VariableBinding["Variable Binding"]
    end
    
    UserCode --> TraceOps
    TraceOps --> BuildGraph
    BuildGraph --> JobCompleter
    JobCompleter --> MemOptimization
    MemOptimization --> OpFusion
    OpFusion --> TaskGraphGen
    TaskGraphGen --> MemAllocation
    MemAllocation --> PlanGen
    PlanGen --> RuntimeInit
    RuntimeInit --> BufferSetup
    BufferSetup --> VariableBinding
```

The compilation process consists of these key stages:

1. **Graph Building**: The user's `build()` method is executed in a special tracing mode that records all operations.
2. **Logical Graph Completion**: The recorded operations are transformed into a complete logical graph with additional system operations.
3. **Optimization**: The graph undergoes various optimizations like memory sharing and operator fusion.
4. **Plan Generation**: The optimized graph is converted into an execution plan with specific tasks and memory allocations.
5. **Runtime Initialization**: The runtime system is initialized with the generated plan.

Sources: [oneflow/core/framework/nn_graph.cpp:460-682](oneflow/core/framework/nn_graph.cpp:460-682), [python/oneflow/nn/graph/graph.py:845-877](python/oneflow/nn/graph/graph.py:845-877)

### Compilation Modes

OneFlow supports multiple compilation modes for different scenarios:

1. **Naive Compilation (Default)**: The master rank compiles the full plan and broadcasts it to worker ranks.
2. **Rank-per-process Compilation**: Each rank compiles its own portion of the plan, which is more efficient for large models and distributed training.

The compilation mode can be controlled through environment variables:

```
ONEFLOW_ENABLE_LAZY_SEPARATE_COMPILE=1  # Enable rank-per-process compilation
```

Sources: [oneflow/core/framework/nn_graph.cpp:499-538](oneflow/core/framework/nn_graph.cpp:499-538), [oneflow/core/framework/nn_graph.cpp:425-494](oneflow/core/framework/nn_graph.cpp:425-494)

## Memory Management and Optimization

OneFlow's static graph system includes sophisticated memory management and optimization techniques to minimize memory usage and maximize performance.

```mermaid
graph TD
    subgraph "Memory Optimization Algorithms"
        MemSizeFirst["Memory Size First Algorithm"]
        LifetimeFirst["Lifetime First Algorithm"]
        TimeLineAlgo["Timeline Algorithm"]
        MemVolumeFirst["Memory Volume First Algorithm"]
    end
    
    subgraph "Memory Management Techniques"
        MemSharing["Memory Sharing"]
        InplaceOps["In-place Operations"]
        LogicalChain["Logical Chain Optimization"]
        CompactMem["Memory Compaction"]
    end
    
    subgraph "Configuration Options"
        EnableCompressMem["enable_compress_memory"]
        ChooseBestAlloc["enable_choose_best_memory_allocation"]
        InplaceOptimization["allow_fuse_add_to_output"]
    end
    
    MemSizeFirst --> MemSharing
    LifetimeFirst --> MemSharing
    TimeLineAlgo --> MemSharing
    MemVolumeFirst --> MemSharing
    
    MemSharing --> LogicalChain
    InplaceOps --> LogicalChain
    LogicalChain --> CompactMem
    
    EnableCompressMem --> MemSharing
    ChooseBestAlloc --> |"Selects algorithm"| MemSizeFirst
    ChooseBestAlloc --> |"Selects algorithm"| LifetimeFirst
    ChooseBestAlloc --> |"Selects algorithm"| TimeLineAlgo
    ChooseBestAlloc --> |"Selects algorithm"| MemVolumeFirst
    InplaceOptimization --> InplaceOps
```

### Memory Allocation Algorithms

OneFlow provides multiple memory allocation algorithms that can be selected based on your model and performance requirements:

1. **Memory Size First Algorithm**: Prioritizes allocating memory for larger tensors first.
2. **Lifetime First Algorithm**: Allocates memory based on tensor lifetimes, prioritizing tensors with longer lifetimes.
3. **Timeline Algorithm**: Uses a timeline-based approach to allocate memory.
4. **Memory Volume First Algorithm**: Prioritizes tensors with large memory volume (size × lifetime).

These algorithms can be enabled through the graph configuration:

```python
graph.config.enable_choose_best_memory_allocation(True)  # Try all algorithms and choose the best
graph.config.enable_compress_memory(True)  # Enable aggressive memory compression
```

Sources: [oneflow/core/job/intra_job_mem_sharing_util.cpp:337-425](oneflow/core/job/intra_job_mem_sharing_util.cpp:337-425), [python/oneflow/nn/graph/graph_config.py:343-376](python/oneflow/nn/graph/graph_config.py:343-376)

### Logical Chain Optimization

OneFlow uses a technique called "Logical Chain" to optimize memory usage across related operations:

```python
graph.config.enable_straighten_algorithm("MemoryFirst")  # Optimize for memory usage
```

The available straighten algorithm options are:
- `"Disable"`: No optimization
- `"SpeedFirst"`: Optimize for execution speed
- `"MemoryFirst"`: Optimize for memory usage (default)
- `"OverlapCpuGpu"`: Optimize CPU and GPU operation overlap
- `"DelayShortGpu"`: Delay short GPU operations for better overlapping

Sources: [python/oneflow/nn/graph/graph_config.py:295-341](python/oneflow/nn/graph/graph_config.py:295-341), [oneflow/core/graph/straighten_nodes.cpp:90-203](oneflow/core/graph/straighten_nodes.cpp:90-203)

## Execution Model

After compilation, the graph is executed using OneFlow's actor-based execution system. This system efficiently schedules and executes tasks on available hardware.

```mermaid
graph TD
    subgraph "Runtime Components"
        Plan["Execution Plan"]
        Runtime["Runtime System"]
        ThreadManager["Thread Manager"]
        Actors["Actor System"]
    end
    
    subgraph "Execution Flow"
        InputTensors["Input Tensors"]
        TaskExecution["Task Execution"]
        RegisterManagement["Register Management"]
        KernelExecution["Kernel Execution"]
        OutputTensors["Output Tensors"]
    end
    
    Plan --> Runtime
    Runtime --> ThreadManager
    ThreadManager --> Actors
    
    InputTensors --> TaskExecution
    TaskExecution --> RegisterManagement
    RegisterManagement --> KernelExecution
    KernelExecution --> OutputTensors
    
    Actors --> TaskExecution
```

The execution model consists of these key components:

1. **Execution Plan**: Contains the compiled tasks, memory allocations, and execution order.
2. **Runtime System**: Manages the overall execution process.
3. **Thread Manager**: Schedules tasks across available threads.
4. **Actor System**: Executes individual tasks and manages dependencies.
5. **Registers**: Intermediate tensors used for data transfer between tasks.

Sources: [oneflow/core/lazy/actor/light_actor.cpp:113-219](oneflow/core/lazy/actor/light_actor.cpp:113-219), [oneflow/core/lazy/actor/actor.cpp:1-100](oneflow/core/lazy/actor/actor.cpp:1-100)

### Task Execution Flow

When a graph is called with input tensors:

1. Input tensors are converted to registers (regsts) for the execution system.
2. The runtime system schedules and executes tasks according to the plan.
3. Each task is executed by an actor, which performs the computation and manages memory.
4. Output registers are converted back to tensors and returned to the user.

Subsequent calls to the graph reuse the compiled plan, avoiding the overhead of recompilation.

Sources: [oneflow/core/framework/nn_graph.cpp:682-750](oneflow/core/framework/nn_graph.cpp:682-750)

## Advanced Features

OneFlow's static graph system includes several advanced features to support complex model training and deployment scenarios.

### Dynamic Shape Support with Graph Cache

To handle inputs with varying shapes, OneFlow provides a graph caching mechanism:

```mermaid
graph TD
    subgraph "Graph Caching System"
        InputTensors["Input Tensors"]
        ShapeHash["Shape Hashing"]
        CacheLookup["Cache Lookup"]
        GraphCompilation["Graph Compilation"]
        CacheStorage["LRU Cache"]
    end
    
    subgraph "Execution"
        CachedGraph["Cached Graph"]
        Execution["Graph Execution"]
        Output["Output Tensors"]
    end
    
    InputTensors --> ShapeHash
    ShapeHash --> CacheLookup
    CacheLookup -- "Cache hit" --> CachedGraph
    CacheLookup -- "Cache miss" --> GraphCompilation
    GraphCompilation --> CacheStorage
    CacheStorage --> CachedGraph
    CachedGraph --> Execution
    Execution --> Output
```

When enabled, the system:
1. Hashes the input tensor shapes
2. Looks up the hash in a cache
3. If found, uses the cached graph
4. If not found, compiles a new graph and adds it to the cache

This feature can be enabled with:

```python
# Enable graph caching for dynamic shapes
my_graph = MyGraph()
my_graph._run_with_cache = True
my_graph._dynamic_input_graph_cache = GraphCache(my_graph, cache_size=10)
```

Sources: [python/oneflow/nn/graph/cache.py:96-247](python/oneflow/nn/graph/cache.py:96-247)

### State Management

OneFlow's static graph system provides methods to save and load the state of a graph:

1. **state_dict()**: Returns a dictionary containing the state of the graph
2. **load_state_dict()**: Loads a state dictionary into the graph
3. **runtime_state_dict()**: Returns a dictionary containing the runtime state of the graph
4. **load_runtime_state_dict()**: Loads a runtime state dictionary into the graph

These methods are useful for checkpointing and resuming training.

Sources: [python/oneflow/nn/graph/graph.py:382-464](python/oneflow/nn/graph/graph.py:382-464)

### Graph Optimization Options

OneFlow provides various optimization options for static graphs:

1. **Mixed Precision Training**:
   ```python
   graph.config.enable_amp(True, dtype=flow.float16)
   ```

2. **ZeRO Optimization** (for distributed training):
   ```python
   graph.config.enable_zero(True, stage=2, shard_min_size=1024)
   ```

3. **Operator Fusion**:
   ```python
   graph.config.allow_fuse_model_update_ops(True)
   graph.config.allow_fuse_add_to_output(True)
   graph.config.allow_fuse_cast_scale(True)
   ```

4. **Gradient Accumulation**:
   ```python
   graph.config.set_gradient_accumulation_steps(4)
   ```

Sources: [python/oneflow/nn/graph/graph_config.py:50-248](python/oneflow/nn/graph/graph_config.py:50-248)

## Conclusion

OneFlow's static graph execution system provides a powerful and flexible way to optimize neural network models for training and inference. By compiling models into optimized execution plans, it achieves better performance than eager execution while maintaining a user-friendly programming model.

Key benefits of static graph execution include:
- Improved performance through graph optimization
- Reduced memory usage through memory sharing and optimization
- Better hardware utilization through task scheduling and parallelism
- Support for advanced features like mixed precision training and ZeRO optimization

The system is designed to be easy to use, requiring minimal changes to convert eager code to static graph mode, while providing extensive configuration options for advanced users.

---

# Page: Build System and CI/CD

# Build System and CI/CD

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
- [docs/source/troubleshooting.md](docs/source/troubleshooting.md)
- [oneflow/ir/oneflow-lite/schemas/install_flatcc.cmake](oneflow/ir/oneflow-lite/schemas/install_flatcc.cmake)
- [python/oneflow/__main__.py](python/oneflow/__main__.py)
- [tools/clean_generated_api.py](tools/clean_generated_api.py)
- [tools/create_pip_index.py](tools/create_pip_index.py)
- [tools/generate_header_list.py](tools/generate_header_list.py)
- [tools/generate_pip_version.py](tools/generate_pip_version.py)
- [tools/oneflow-tblgen/CMakeLists.txt](tools/oneflow-tblgen/CMakeLists.txt)
- [tools/oneflow-tblgen/op_schema_emitter.cpp](tools/oneflow-tblgen/op_schema_emitter.cpp)

</details>



This document describes OneFlow's build system and continuous integration/continuous deployment (CI/CD) pipeline. It covers the CMake-based build process, dependency management, supported platforms, and the automated testing and release workflows. This information is useful for developers wanting to build OneFlow from source or understand the automated build, test, and release processes.

## Build System Overview

OneFlow uses CMake as its build system to manage compilation across different platforms, handle dependencies, and generate appropriate build files. The build system supports both CPU-only and CUDA-enabled configurations, various compiler toolchains, and can produce both Python bindings and a C++ API.

```mermaid
graph TD
    subgraph "Build System Components"
        CMakeLists["CMakeLists.txt"] --> BuildConfig["Build Configuration"]
        BuildConfig --> CPUConfig["CPU Config"]
        BuildConfig --> CUDAConfig["CUDA Config"]
        CMakeLists --> ThirdParty["Third-Party Dependencies"]
        CMakeLists --> BuildTargets["Build Targets"]
        BuildTargets --> PythonAPI["Python API\n(oneflow_internal)"]
        BuildTargets --> CPPAPI["C++ API\n(oneflow_cpp)"]
        BuildTargets --> CoreLib["Core Library\n(oneflow)"]
        CMakeLists --> CacheConfigs["Cache Configurations\n(cmake/caches/)"]
    end
```

Sources: [CMakeLists.txt](), [cmake/oneflow.cmake](), [cmake/third_party.cmake]()

### CMake Configuration and Build Options

The main configuration is defined in `CMakeLists.txt` with additional logic in supporting files like `cmake/oneflow.cmake` and `cmake/third_party.cmake`. The build system uses CMake cache files in `cmake/caches/` for different predefined configurations.

Key build options include:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_CUDA` | ON | Enable CUDA support |
| `BUILD_PYTHON` | ON | Build Python bindings |
| `BUILD_CPP_API` | OFF | Build C++ API |
| `BUILD_TESTING` | OFF | Enable tests |
| `BUILD_RDMA` | OFF | Enable RDMA support |
| `WITH_MLIR` | OFF | Enable MLIR support |
| `WITH_COCOAPI` | ON | Include COCO API |
| `WITH_ONEDNN` | ON | Include OneDNN support |

The build system defines a variety of targets, as illustrated below:

```mermaid
graph TD
    subgraph "Build Targets"
        oneflow_deps["oneflow_deps\n(third party dependencies)"]
        of_protoobj["of_protoobj\n(protobuf objects)"]
        of_functional_obj["of_functional_obj\n(functional API)"]
        of_git_version["of_git_version\n(versioning)"]
        
        oneflow_deps --> oneflow["oneflow\n(core library)"]
        of_protoobj --> oneflow
        of_functional_obj --> oneflow
        of_git_version --> oneflow
        
        oneflow --> oneflow_internal["oneflow_internal\n(Python bindings)"]
        oneflow --> oneflow_cpp["oneflow_cpp\n(C++ API)"]
        oneflow --> oneflow_testexe["oneflow_testexe\n(test executable)"]
        
        of_format["of_format\n(code formatting)"]
        of_tidy["of_tidy\n(static analysis)"]
    end
```

Sources: [cmake/oneflow.cmake:223-245](), [cmake/oneflow.cmake:460-483](), [CMakeLists.txt:8-25]()

### Building from Source

To build OneFlow from source, you typically follow these steps:

1. Clone the repository
2. Create a build directory
3. Configure with CMake, selecting the appropriate cache configuration
4. Build using make or ninja
5. Install or add to your Python path

For specific platforms, there are predefined cache files that set appropriate options:

```bash
# For CPU-only configuration (in China)
cmake .. -C ../cmake/caches/cn/cpu.cmake

# For CUDA configuration (in China)
cmake .. -C ../cmake/caches/cn/cuda.cmake -DCMAKE_CUDA_ARCHITECTURES=80 \
  -DCUDA_TOOLKIT_ROOT_DIR=/usr/local/cuda -DCUDNN_ROOT_DIR=/usr/local/cudnn
```

Sources: [README.md:97-142](), [cmake/caches/ci/cpu.cmake](), [cmake/caches/ci/cuda.cmake]()

### Third-Party Dependencies

OneFlow depends on numerous third-party libraries that are either downloaded or built from source during the build process. The main ones include:

```mermaid
graph TD
    subgraph "Third-Party Dependencies"
        ThirdParty["third_party.cmake"] --> Protobuf["protobuf.cmake"]
        ThirdParty --> Glog["glog.cmake"]
        ThirdParty --> GTest["googletest.cmake"]
        ThirdParty --> Eigen["eigen.cmake"]
        ThirdParty --> OpenCV["opencv.cmake"]
        ThirdParty --> Zlib["zlib.cmake"]
        ThirdParty --> RE2["re2.cmake"]
        ThirdParty --> JSON["json.cmake"]
        
        ThirdParty --> CUDA["CUDA Dependencies"]
        CUDA --> NCCL["nccl.cmake"]
        CUDA --> CUDNN["cudnn"]
        CUDA --> CUTLASS["cutlass.cmake"]
        CUDA --> FlashAttention["flash_attention.cmake"]
        
        ThirdParty --> Network["Network Dependencies"]
        Network --> GRPC["grpc.cmake"]
        Network --> ABSL["absl.cmake"]
    end
```

The third-party dependencies are managed in `cmake/third_party.cmake` with individual CMake files for each library in `cmake/third_party/`. The build system can use mirrors for downloading dependencies, which is particularly useful in regions with restricted internet access.

Sources: [cmake/third_party.cmake](), [cmake/third_party/protobuf.cmake](), [cmake/third_party/grpc.cmake](), [cmake/third_party/eigen.cmake](), [cmake/third_party/googletest.cmake](), [cmake/third_party/glog.cmake]()

## CI/CD Pipeline

OneFlow uses GitHub Actions for continuous integration and continuous deployment. The CI/CD system automates building, testing, and releasing the library.

### CI/CD Workflow Overview

The CI/CD pipeline consists of several GitHub Actions workflows:

```mermaid
graph TD
    subgraph "CI/CD Workflows"
        PR["Pull Request"] --> TestWorkflow["test.yml\n(Main CI Workflow)"]
        PR --> CheckFormat["Check license and format"]
        MergeToMaster["Merge to master"] --> ReleaseWorkflow["release.yml\n(Release Workflow)"]
        MergeToMaster --> SimpleCI["simple.yml\n(Fast CI)"]
        MergeToMaster --> CanaryWorkflow["canary.yml\n(Canary Workflow)"]
        Schedule["Scheduled builds"] --> NightlyRelease["Nightly Release"]
        
        TestWorkflow --> BuildMatrix["Build Matrix (CPU/CUDA)"]
        TestWorkflow --> TestMatrix["Test Matrix"]
        
        BuildMatrix --> BuildOneflow["Build OneFlow"]
        TestMatrix --> TestOneflow["Test OneFlow"]
        
        ReleaseWorkflow --> BuildWheel["Build Wheels"]
        ReleaseWorkflow --> PublishArtifacts["Publish to OSS Bucket"]
        
        CanaryWorkflow --> BuildCanary["Build Canary Release"]
        CanaryWorkflow --> PublishCanary["Publish Canary"]
    end
```

Sources: [.github/workflows/test.yml](), [.github/workflows/release.yml](), [.github/workflows/simple.yml](), [.github/workflows/canary.yml]()

### Main CI Workflow (test.yml)

The main CI workflow is defined in `test.yml` and runs on every pull request. It:

1. Checks license headers and code formatting
2. Builds OneFlow with different configurations (CPU, CUDA, etc.)
3. Runs tests (unit tests, module API tests, distributed tests)
4. Reports status back to the PR

This workflow uses a build matrix to test across different configurations and platforms, and employs a caching system to speed up builds.

```mermaid
graph TD
    subgraph "test.yml Workflow"
        PR["Pull Request"] --> CheckLicense["Check License/Format"]
        PR --> SourceInfo["Collect Source Info"]
        PR --> FindBuildCache["Find Build Cache"]
        
        FindBuildCache --> BuildMatrix["Generate Build Matrix"]
        BuildMatrix --> BuildCPU["Build CPU"]
        BuildMatrix --> BuildCUDA["Build CUDA"]
        BuildMatrix --> BuildSanitized["Build Sanitized Versions"]
        
        BuildCPU --> FindTestCache["Find Test Cache"]
        BuildCUDA --> FindTestCache
        
        FindTestCache --> TestMatrix["Generate Test Matrix"]
        TestMatrix --> TestCPU["Test CPU Builds"]
        TestMatrix --> TestCUDA["Test CUDA Builds"]
        
        TestMatrix --> DistTestMatrix["Distributed Test Matrix"]
        DistTestMatrix --> TestDistributed["Run Distributed Tests"]
    end
```

The build and test matrix covers:
- Different platforms (CPU, CUDA)
- Various Python versions
- Different compiler configurations
- Standard and sanitized builds (ASAN, TSAN, etc.)

Sources: [.github/workflows/test.yml:32-638]()

### Release Process

The release process is automated through the `release.yml` workflow and can be triggered by:
- Pushing to a release branch
- Scheduled runs (for nightly builds)
- Manual dispatch

The release process:
1. Builds wheels for different Python versions and platforms (CPU, CUDA)
2. Uploads artifacts to an OSS bucket
3. Creates PyPI indexes for installation
4. Updates API documentation

```mermaid
graph TD
    subgraph "Release Process"
        Trigger["Release Trigger"] --> BuildMatrix["Generate Build Matrix"]
        BuildMatrix --> BuildCPU["Build CPU Wheels"]
        BuildMatrix --> BuildCUDA["Build CUDA Wheels"]
        
        BuildCPU --> UploadCPU["Upload CPU Artifacts"]
        BuildCUDA --> UploadCUDA["Upload CUDA Artifacts"]
        
        UploadCPU --> CreateIndex["Create PyPI Index"]
        UploadCUDA --> CreateIndex
        
        CreateIndex --> PublishRelease["Publish Release"]
    end
```

For specialized releases, there are additional workflows:
- `canary.yml` for experimental builds
- `priv_release.yml` for private releases
- `community_release.yml` for community-edition releases

Sources: [.github/workflows/release.yml](), [.github/workflows/canary.yml](), [.github/workflows/priv_release.yml](), [.github/workflows/community_release.yml]()

### Building Wheels for Distribution

The build system includes scripts and Docker configurations for building manylinux-compatible wheels. This ensures that the released wheels work across a wide range of Linux distributions.

The main wheel building process is handled by:

1. Docker images for building in a manylinux environment
2. Python scripts (`build_wheel.py`) to coordinate the build process
3. GitHub Actions workflows to automate the process

Sources: [docker/package/manylinux/build_wheel.py](), [tools/generate_pip_version.py](), [tools/create_pip_index.py]()

## Utility Tools and Scripts

OneFlow includes various utility tools and scripts for development:

### Code Formatting and Static Analysis

The build system includes targets for code formatting and static analysis:

- `of_format`: Formats code using clang-format and other formatters
- `of_tidy`: Runs clang-tidy for static analysis

These tools help maintain code quality and consistency.

Sources: [cmake/oneflow.cmake:133-155](), [ci/check/run_clang_format.py](), [ci/check/run_clang_tidy.py]()

### Version Generation

The build system generates version information based on git tags and builds:

```bash
python tools/generate_pip_version.py --cuda=11.8 --src=. --out=version.py
```

This script creates a version string that includes:
- Base version (e.g., 1.0.0)
- For nightly builds: a date suffix
- Compute platform (e.g., +cu118 for CUDA 11.8)
- For development builds: Git hash

Sources: [tools/generate_pip_version.py](), [cmake/oneflow.cmake:157-170]()

## Troubleshooting Build Issues

Common build issues include:

| Issue | Solution |
|-------|----------|
| Missing dependencies | Install required system packages |
| CUDA compatibility issues | Ensure NVIDIA driver version meets requirements |
| CMake configuration errors | Check that the selected configuration is appropriate for your system |
| Compilation failures | See detailed error messages, update compiler if needed |

For more detailed troubleshooting information, refer to the [Troubleshooting guide](docs/source/troubleshooting.md).

Sources: [docs/source/troubleshooting.md]()

## Platform Support

OneFlow's build system primarily targets:
- Linux (full support, including CUDA)
- macOS (limited support, CPU-only)

Windows support is limited and may require additional configuration.

The build system automatically detects the platform and applies appropriate settings, but you may need to specify platform-specific options for optimal performance.

Sources: [CMakeLists.txt:60-64](), [cmake/platform.cmake](), [cmake/oneflow.cmake:14-20]()

---

# Page: Development

# Development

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
- [docs/source/cuda.rst](docs/source/cuda.rst)
- [docs/source/environment_variables.rst](docs/source/environment_variables.rst)
- [docs/source/troubleshooting.md](docs/source/troubleshooting.md)
- [oneflow/api/python/env/env.cpp](oneflow/api/python/env/env.cpp)
- [oneflow/api/python/env/env.h](oneflow/api/python/env/env.h)
- [oneflow/api/python/framework/autocast.cpp](oneflow/api/python/framework/autocast.cpp)
- [oneflow/api/python/framework/random_generator.cpp](oneflow/api/python/framework/random_generator.cpp)
- [oneflow/core/autograd/gradient_funcs/broadcast_binary_ops.cpp](oneflow/core/autograd/gradient_funcs/broadcast_binary_ops.cpp)
- [oneflow/core/ep/common/primitive/broadcast_elementwise_unary.h](oneflow/core/ep/common/primitive/broadcast_elementwise_unary.h)
- [oneflow/core/ep/common/primitive/util.h](oneflow/core/ep/common/primitive/util.h)
- [oneflow/core/ep/cpu/primitive/broadcast_elementwise_unary.cpp](oneflow/core/ep/cpu/primitive/broadcast_elementwise_unary.cpp)
- [oneflow/core/ep/cuda/primitive/broadcast_elementwise_unary.cu](oneflow/core/ep/cuda/primitive/broadcast_elementwise_unary.cu)
- [oneflow/core/ep/test/primitive/unary_test.cpp](oneflow/core/ep/test/primitive/unary_test.cpp)
- [oneflow/core/framework/autocast.cpp](oneflow/core/framework/autocast.cpp)
- [oneflow/core/framework/autocast.h](oneflow/core/framework/autocast.h)
- [oneflow/core/framework/random_generator.cpp](oneflow/core/framework/random_generator.cpp)
- [oneflow/core/framework/random_generator.h](oneflow/core/framework/random_generator.h)
- [oneflow/core/functional/tensor_processor.cpp](oneflow/core/functional/tensor_processor.cpp)
- [oneflow/core/functional/tensor_processor.h](oneflow/core/functional/tensor_processor.h)
- [oneflow/core/job/env.proto](oneflow/core/job/env.proto)
- [oneflow/core/job/env_global_objects_scope.cpp](oneflow/core/job/env_global_objects_scope.cpp)
- [oneflow/core/job/env_global_objects_scope.h](oneflow/core/job/env_global_objects_scope.h)
- [oneflow/core/job/graph_scope_vars.cpp](oneflow/core/job/graph_scope_vars.cpp)
- [oneflow/core/job/graph_scope_vars.h](oneflow/core/job/graph_scope_vars.h)
- [oneflow/core/job_rewriter/auto_mixed_precision.h](oneflow/core/job_rewriter/auto_mixed_precision.h)
- [oneflow/ir/oneflow-lite/schemas/install_flatcc.cmake](oneflow/ir/oneflow-lite/schemas/install_flatcc.cmake)
- [oneflow/user/kernels/distributions/distribution_template_util.cuh](oneflow/user/kernels/distributions/distribution_template_util.cuh)
- [oneflow/user/kernels/random_mask_generator.cpp](oneflow/user/kernels/random_mask_generator.cpp)
- [oneflow/user/kernels/random_mask_generator.cu](oneflow/user/kernels/random_mask_generator.cu)
- [oneflow/user/kernels/random_seed_util.cpp](oneflow/user/kernels/random_seed_util.cpp)
- [oneflow/user/kernels/random_seed_util.h](oneflow/user/kernels/random_seed_util.h)
- [oneflow/user/kernels/reduce_like_kernels.cpp](oneflow/user/kernels/reduce_like_kernels.cpp)
- [python/oneflow/__main__.py](python/oneflow/__main__.py)
- [python/oneflow/cuda/__init__.py](python/oneflow/cuda/__init__.py)
- [python/oneflow/cuda/_utils.py](python/oneflow/cuda/_utils.py)
- [python/oneflow/cuda/random.py](python/oneflow/cuda/random.py)
- [python/oneflow/framework/generator.py](python/oneflow/framework/generator.py)
- [python/oneflow/test/graph/test_graph_normal_inplace.py](python/oneflow/test/graph/test_graph_normal_inplace.py)
- [python/oneflow/test/misc/test_env_cuda.py](python/oneflow/test/misc/test_env_cuda.py)
- [python/oneflow/test/modules/test_add.py](python/oneflow/test/modules/test_add.py)
- [python/oneflow/test/modules/test_cast.py](python/oneflow/test/modules/test_cast.py)
- [python/oneflow/test/modules/test_constant_pad.py](python/oneflow/test/modules/test_constant_pad.py)
- [python/oneflow/test/modules/test_div.py](python/oneflow/test/modules/test_div.py)
- [python/oneflow/test/modules/test_equal.py](python/oneflow/test/modules/test_equal.py)
- [python/oneflow/test/modules/test_generator.py](python/oneflow/test/modules/test_generator.py)
- [python/oneflow/test/modules/test_mul.py](python/oneflow/test/modules/test_mul.py)
- [python/oneflow/test/modules/test_sub.py](python/oneflow/test/modules/test_sub.py)
- [python/oneflow/test/modules/test_sum.py](python/oneflow/test/modules/test_sum.py)
- [python/oneflow/test/tensor/test_autocast.py](python/oneflow/test/tensor/test_autocast.py)
- [python/oneflow/test/tensor/test_complex.py](python/oneflow/test/tensor/test_complex.py)
- [python/oneflow/test_utils/automated_test_util/generators.py](python/oneflow/test_utils/automated_test_util/generators.py)
- [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py](python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py)
- [python/oneflow/test_utils/test_util.py](python/oneflow/test_utils/test_util.py)
- [tools/clean_generated_api.py](tools/clean_generated_api.py)
- [tools/create_pip_index.py](tools/create_pip_index.py)
- [tools/generate_header_list.py](tools/generate_header_list.py)
- [tools/generate_pip_version.py](tools/generate_pip_version.py)
- [tools/oneflow-tblgen/CMakeLists.txt](tools/oneflow-tblgen/CMakeLists.txt)
- [tools/oneflow-tblgen/op_schema_emitter.cpp](tools/oneflow-tblgen/op_schema_emitter.cpp)

</details>



This page provides comprehensive information for contributors who want to develop, build, test, and contribute to the OneFlow project. It covers setting up a development environment, understanding the build system, running tests, and navigating the continuous integration (CI) process.

## Environment Setup

Before you start contributing to OneFlow, you need to set up your development environment.

### System Requirements

OneFlow supports the following environments:

- **Operating Systems**: Linux (primary development platform), macOS (limited features)
- **Python Versions**: 3.7-3.11
- **Compilers**:
  - GCC 9+ 
  - Clang 5+ 
  - Apple Clang 12+
- **CUDA** (optional):
  - CUDA Toolkit 10.0 or above
  - CUDA architecture 60 or above
  - Nvidia driver version 440.33 or above

### Setting Up the Development Environment

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Oneflow-Inc/oneflow.git
   cd oneflow
   ```

2. **Install dependencies**:
   ```bash
   apt install -y libopenblas-dev nasm g++ gcc python3-pip cmake autoconf libtool
   python3 -m pip install -r ci/requirements.txt
   python3 -m pip install -r dev-requirements.txt
   ```

3. **Build OneFlow from source**:
   ```bash
   mkdir build
   cd build
   cmake .. -C ../cmake/caches/international/cuda.cmake -DCMAKE_CUDA_ARCHITECTURES=80
   make -j$(nproc)
   ```

4. **Set up PYTHONPATH**:
   ```bash
   source source.sh
   ```

Sources: [README.md:76-165](), [.github/workflows/test.yml:157-164]()

## Build System

OneFlow uses CMake as its build system. Understanding the build system is important for developers to contribute effectively.

### Directory Structure

```
oneflow/
├── cmake/             # CMake modules and configuration files
├── ci/                # Continuous Integration scripts
├── oneflow/           # C++ source code
│   ├── core/          # Core implementation
│   ├── user/          # User-facing functionality
│   ├── api/           # API implementation (C++ and Python)
│   └── python/        # Python binding code
├── python/            # Python package
├── tools/             # Development and build tools
└── test/              # Tests
```

### CMake Configuration Options

OneFlow's build system provides several configuration options to customize the build:

| Option | Description | Default |
|--------|-------------|---------|
| `BUILD_CUDA` | Build with CUDA support | ON |
| `BUILD_PYTHON` | Build Python API | ON |
| `BUILD_TESTING` | Enable testing | OFF |
| `BUILD_CPP_API` | Build C++ API | OFF |
| `WITH_MLIR` | Build with MLIR support | OFF |
| `WITH_ONEDNN` | Build with OneDNN support | ON |
| `WITH_COCOAPI` | Build with COCO API | ON |
| `THIRD_PARTY_MIRROR` | Mirror for third-party dependencies | "" |

To configure the build with specific options:

```bash
cmake .. -DBUILD_CUDA=ON -DBUILD_TESTING=ON
```

### Pre-configured Cache Files

For convenience, OneFlow provides pre-configured cache files for common build configurations:

- `cmake/caches/ci/cpu.cmake`: CPU-only build for CI
- `cmake/caches/ci/cuda.cmake`: CUDA-enabled build for CI
- `cmake/caches/international/cpu.cmake`: CPU-only build with international mirrors
- `cmake/caches/international/cuda.cmake`: CUDA-enabled build with international mirrors
- `cmake/caches/cn/cpu.cmake`: CPU-only build with China-specific mirrors
- `cmake/caches/cn/cuda.cmake`: CUDA-enabled build with China-specific mirrors

To use a cache file:

```bash
cmake .. -C ../cmake/caches/international/cuda.cmake
```

### Third-Party Dependencies

OneFlow depends on several third-party libraries which are automatically downloaded and built by the build system:

- protobuf
- glog
- googletest
- libjpeg-turbo
- opencv
- eigen
- half
- re2
- json
- flatbuffers
- hwloc
- oneDNN (if enabled)
- CUDA libraries (if CUDA is enabled)

The build system downloads these dependencies from either their original sources or from mirrors specified by the `THIRD_PARTY_MIRROR` option.

Sources: [CMakeLists.txt:1-230](), [cmake/oneflow.cmake:1-240](), [cmake/third_party.cmake:1-100]()

## Build Process Diagram

```mermaid
flowchart TD
    subgraph "Build Process"
        cmake["CMake Configuration"]
        third_party["Build Third-Party Dependencies"]
        proto["Build Protocol Buffers"]
        functional["Generate Functional API"]
        core["Build Core Library"]
        python["Build Python Bindings"]
        test["Build Tests"]
        package["Create Package"]

        cmake --> third_party
        third_party --> proto
        proto --> functional
        functional --> core
        core --> python
        core --> test
        python --> package
    end
```

Sources: [cmake/oneflow.cmake:184-246](), [CMakeLists.txt:219-230]()

## Code Style and Formatting

OneFlow maintains a consistent code style across the codebase. The project uses automated formatting tools to ensure consistency.

### C++ Code Style

OneFlow uses clang-format to automatically format C++ code. The style is defined in the `.clang-format` file at the repository root.

To format C++ code:

```bash
python3 ci/check/run_clang_format.py --source_dir oneflow --fix
```

### Python Code Style

OneFlow uses black for Python code formatting.

To format Python code:

```bash
python3 ci/check/run_py_format.py --source_dir $PWD --fix
```

### CMake Code Style

For CMake files, the codebase uses cmake-format.

To format CMake files:

```bash
python3 ci/check/run_cmake_format.py --source_dir $PWD --fix
```

### License Headers

All source files must have the appropriate license header. The CI system checks for this.

To add missing license headers:

```bash
python3 ci/check/run_license_format.py -i oneflow --fix
python3 ci/check/run_license_format.py -i python --fix
```

Sources: [.github/workflows/test.yml:87-139](), [cmake/oneflow.cmake:133-146]()

## Testing Framework

OneFlow has a comprehensive testing framework to ensure code quality and correctness.

### Test Types

1. **Unit Tests**: Test individual components of the codebase.
2. **Module Tests**: Test specific functionality modules.
3. **Integration Tests**: Test the interaction between different components.
4. **Automated Tests**: Automatically generated tests that compare OneFlow's behavior with PyTorch.

### Running Tests

To run tests locally:

1. **Build with testing enabled**:
   ```bash
   cmake .. -DBUILD_TESTING=ON
   make -j$(nproc)
   ```

2. **Run C++ tests**:
   ```bash
   ./bin/oneflow_testexe
   ```

3. **Run Python tests**:
   ```bash
   source build/source.sh
   python3 -m oneflow.test.modules.test_add
   ```

4. **Run all tests**:
   ```bash
   bash ci/test/1node_op_test.sh
   ```

### Automated Testing Against PyTorch

OneFlow includes an automated testing framework that compares its behavior with PyTorch. This helps ensure API compatibility and identical results.

```python
# Example of using automated testing
from oneflow.test_utils.automated_test_util import *

@autotest(n=5)
def test_example(test_case):
    x = random_tensor().to(float)
    y = random_tensor().to(float)
    z = torch.add(x, y)
    return z
```

This system automatically generates test cases and verifies that OneFlow produces the same results as PyTorch.

Sources: [.github/workflows/test.yml:638-636](), [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py:1-200]()

## Testing Architecture

```mermaid
flowchart TD
    subgraph "Testing System"
        unit["C++ Unit Tests"]
        module["Python Module Tests"]
        integration["Integration Tests"]
        automated["Automated Tests vs PyTorch"]
        
        test_runner["Test Runner"]
        ci["CI System"]
        
        unit --> test_runner
        module --> test_runner
        integration --> test_runner
        automated --> test_runner
        
        test_runner --> ci
    end
    
    subgraph "Automated Test Framework"
        generator["Test Case Generator"]
        dual_obj["PyTorch/OneFlow Dual Object"]
        comparator["Result Comparator"]
        
        generator --> dual_obj
        dual_obj --> comparator
    end
```

Sources: [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py:64-106](), [.github/workflows/test.yml:638-636]()

## Continuous Integration and Deployment

OneFlow uses GitHub Actions for continuous integration and deployment. The CI system automatically builds and tests the code on multiple platforms and configurations.

### CI Workflow

The CI workflow consists of several jobs:

1. **Check license and format**: Verifies that all files have proper license headers and code formatting.
2. **Static analysis**: Performs static code analysis to catch potential issues.
3. **Build**: Builds OneFlow in various configurations (CPU, CUDA, Debug, Release).
4. **Test**: Runs tests on the built artifacts.
5. **Release**: Builds and publishes release packages.

### Build Matrix

The CI system builds OneFlow with different configurations:

| Configuration | Description |
|---------------|-------------|
| CPU | Build without CUDA support |
| CUDA | Build with CUDA support |
| Debug | Debug build with debugging symbols |
| Release | Optimized release build |
| ASAN/UBSAN | Build with address and undefined behavior sanitizers |
| TSAN | Build with thread sanitizer |

### Release Process

OneFlow releases are automatically built and published by the CI system. The release process includes:

1. Building OneFlow for different platforms and Python versions
2. Running tests to ensure quality
3. Creating wheel packages
4. Publishing the packages to PyPI

### Local Testing Before Push

Before pushing code, it's recommended to run the same checks locally that the CI system will run:

```bash
# Check formatting
python3 ci/check/run_clang_format.py --source_dir oneflow
python3 ci/check/run_py_format.py --source_dir python
python3 ci/check/run_cmake_format.py --source_dir $PWD

# Check license headers
python3 ci/check/run_license_format.py -i oneflow -c
python3 ci/check/run_license_format.py -i python -c

# Run tests
bash ci/test/1node_op_test.sh
```

Sources: [.github/workflows/test.yml:1-636](), [.github/workflows/release.yml:1-253](), [.github/workflows/simple.yml:1-228]()

## CI/CD Pipeline Diagram

```mermaid
flowchart TD
    PR["Pull Request"]
    checkFormat["Check Format & License"]
    staticAnalysis["Static Analysis"]
    buildMatrix["Build Matrix"]
    testSuite["Test Suite"]
    release["Release"]
    
    PR --> checkFormat
    checkFormat --> staticAnalysis
    staticAnalysis --> buildMatrix
    buildMatrix --> testSuite
    
    subgraph "Build Matrix"
        buildCPU["Build CPU"]
        buildCUDA["Build CUDA"]
        buildASAN["Build ASAN/UBSAN"]
        buildTSAN["Build TSAN"]
    end
    
    subgraph "Test Suite"
        testCPU["Test CPU"]
        testCUDA["Test CUDA"]
        testDistr["Test Distributed"]
    end
    
    merge["Merge to Master"]
    testSuite --> merge
    merge --> release
    
    classDef critical fill:#f9f,stroke:#333,stroke-width:1px;
    class checkFormat,testSuite critical;
```

Sources: [.github/workflows/test.yml:32-636](), [.github/workflows/release.yml:50-252]()

## Contributing Workflow

To contribute to OneFlow, follow these steps:

1. **Fork the repository**: Create your own fork of the repository on GitHub.

2. **Clone your fork**: 
   ```bash
   git clone https://github.com/yourusername/oneflow.git
   ```

3. **Set up the development environment**: Follow the instructions in the "Environment Setup" section.

4. **Create a feature branch**:
   ```bash
   git checkout -b feature/my-new-feature
   ```

5. **Make your changes**: Implement your feature or bug fix.

6. **Format your code**:
   ```bash
   python3 ci/check/run_clang_format.py --source_dir oneflow --fix
   python3 ci/check/run_py_format.py --source_dir python --fix
   ```

7. **Run tests locally**:
   ```bash
   bash ci/test/1node_op_test.sh
   ```

8. **Commit your changes**:
   ```bash
   git commit -am "Add my new feature"
   ```

9. **Push to your fork**:
   ```bash
   git push origin feature/my-new-feature
   ```

10. **Create a pull request**: Go to the OneFlow repository and create a new pull request from your feature branch.

11. **Address review feedback**: Make changes as requested by reviewers.

12. **Merge**: Once approved, your pull request will be merged into the main codebase.

### Pull Request Guidelines

- Follow the code style guidelines
- Write tests for new features
- Keep pull requests focused on a single change
- Update documentation as needed
- Make sure all tests pass in CI

Sources: [README.md:166-212](), [.github/workflows/test.yml:78-139]()

## Troubleshooting

Here are solutions to common development issues:

### Build Issues

| Issue | Solution |
|-------|----------|
| 'libunwind.h' not found | Add CMake argument `-DWITH_UNWIND=OFF` or install libunwind |
| CUDNN initialization errors | Ensure CUDA and cuDNN are properly installed and compatible |
| Compiler version errors | Ensure you're using a supported compiler (GCC 9+, Clang 5+, or Apple Clang 12+) |
| Out of memory during build | Reduce parallel compilation with `-j` option or add more swap space |

### Test Issues

| Issue | Solution |
|-------|----------|
| Tests failing with CUDA errors | Check CUDA driver and toolkit compatibility |
| Tests failing with memory errors | Run tests with sanitizers enabled to detect memory issues |
| Tests failing in CI but passing locally | Ensure your local environment matches the CI environment |

### Common Runtime Errors

| Error | Solution |
|-------|----------|
| `CUDA_ERROR_ILLEGAL_ADDRESS` | Check for null pointer accesses in CUDA kernels |
| `CUDA_ERROR_OUT_OF_MEMORY` | Reduce batch size or model size to fit in GPU memory |
| `CUDA_ERROR_LAUNCH_FAILED` | Check for errors in CUDA kernel code |

### Getting Help

If you encounter issues not covered here:

1. Search existing GitHub issues
2. Ask for help in the community channels listed in the README
3. File a new issue with detailed information about your problem

Sources: [docs/source/troubleshooting.md:1-15](), [README.md:166-212](), [oneflow/core/job/env_global_objects_scope.cpp:62-304]()

## Development Environment Diagram

```mermaid
flowchart TD
    subgraph "Development Environment"
        source["Source Code"]
        build["Build System (CMake)"]
        test["Test Framework"]
        format["Code Formatting Tools"]
        
        source --> build
        build --> test
        source --> format
        format --> source
    end
    
    subgraph "CI Environment"
        github["GitHub Actions"]
        buildMatrix["Build Matrix"]
        testRunner["Test Runner"]
        
        github --> buildMatrix
        buildMatrix --> testRunner
    end
    
    subgraph "Deployment"
        release["Release Build"]
        package["Package (Wheel)"]
        pypi["PyPI"]
        
        release --> package
        package --> pypi
    end
    
    source --> github
    testRunner --> source
```

Sources: [.github/workflows/test.yml:1-50](), [cmake/oneflow.cmake:13-150](), [CMakeLists.txt:68-120]()

## Additional Resources

- **GitHub Repository**: [https://github.com/Oneflow-Inc/oneflow](https://github.com/Oneflow-Inc/oneflow)
- **Documentation**: [http://docs.oneflow.org/](http://docs.oneflow.org/)
- **API Reference**: [https://oneflow.readthedocs.io/en/master/](https://oneflow.readthedocs.io/en/master/)

For specific development topics, see:
- [Architecture](#2) - Overview of OneFlow's architecture
- [Tensor System](#3) - Details of the tensor system
- [Operator System](#4) - Details of the operator system
- [Neural Networks](#5) - Neural network capabilities
- [Build System and CI/CD](#6) - More on the build system and CI/CD

Sources: [README.md:176-181]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oneflow/api/python/framework/autocast.cpp](oneflow/api/python/framework/autocast.cpp)
- [oneflow/core/autograd/gradient_funcs/broadcast_binary_ops.cpp](oneflow/core/autograd/gradient_funcs/broadcast_binary_ops.cpp)
- [oneflow/core/ep/common/primitive/broadcast_elementwise_unary.h](oneflow/core/ep/common/primitive/broadcast_elementwise_unary.h)
- [oneflow/core/ep/common/primitive/util.h](oneflow/core/ep/common/primitive/util.h)
- [oneflow/core/ep/cpu/primitive/broadcast_elementwise_unary.cpp](oneflow/core/ep/cpu/primitive/broadcast_elementwise_unary.cpp)
- [oneflow/core/ep/cuda/primitive/broadcast_elementwise_unary.cu](oneflow/core/ep/cuda/primitive/broadcast_elementwise_unary.cu)
- [oneflow/core/ep/test/primitive/unary_test.cpp](oneflow/core/ep/test/primitive/unary_test.cpp)
- [oneflow/core/framework/autocast.cpp](oneflow/core/framework/autocast.cpp)
- [oneflow/core/framework/autocast.h](oneflow/core/framework/autocast.h)
- [oneflow/core/functional/tensor_processor.cpp](oneflow/core/functional/tensor_processor.cpp)
- [oneflow/core/functional/tensor_processor.h](oneflow/core/functional/tensor_processor.h)
- [oneflow/core/job_rewriter/auto_mixed_precision.h](oneflow/core/job_rewriter/auto_mixed_precision.h)
- [oneflow/user/kernels/reduce_like_kernels.cpp](oneflow/user/kernels/reduce_like_kernels.cpp)
- [python/oneflow/test/modules/test_add.py](python/oneflow/test/modules/test_add.py)
- [python/oneflow/test/modules/test_cast.py](python/oneflow/test/modules/test_cast.py)
- [python/oneflow/test/modules/test_constant_pad.py](python/oneflow/test/modules/test_constant_pad.py)
- [python/oneflow/test/modules/test_div.py](python/oneflow/test/modules/test_div.py)
- [python/oneflow/test/modules/test_equal.py](python/oneflow/test/modules/test_equal.py)
- [python/oneflow/test/modules/test_mul.py](python/oneflow/test/modules/test_mul.py)
- [python/oneflow/test/modules/test_sub.py](python/oneflow/test/modules/test_sub.py)
- [python/oneflow/test/modules/test_sum.py](python/oneflow/test/modules/test_sum.py)
- [python/oneflow/test/tensor/test_autocast.py](python/oneflow/test/tensor/test_autocast.py)
- [python/oneflow/test/tensor/test_complex.py](python/oneflow/test/tensor/test_complex.py)
- [python/oneflow/test_utils/automated_test_util/generators.py](python/oneflow/test_utils/automated_test_util/generators.py)
- [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py](python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py)
- [python/oneflow/test_utils/test_util.py](python/oneflow/test_utils/test_util.py)

</details>



The OneFlow Testing Framework is a comprehensive system designed to validate the correctness and performance of OneFlow operations. It provides automated tools for comparing OneFlow's behavior against PyTorch, testing both eager and graph execution modes, and generating diverse test cases with various input configurations.

## Overview

OneFlow's testing framework consists of several key components:

1. **Automated Test Utility**: Tools for automatic testing of OneFlow operations against PyTorch
2. **Dual Object System**: A system that simultaneously manipulates both PyTorch and OneFlow tensors
3. **Test Generators**: Utilities for generating random test data with different shapes, types, and device placements
4. **Test Runners**: Functions for executing tests in different execution modes (eager and graph)

```mermaid
graph TD
    subgraph "OneFlow Testing Framework"
        AutoTest["Autotest Decorator"]
        DualObj["Dual Object System"]
        Generators["Test Generators"]
        TestRunners["Test Runners"]
        
        AutoTest --> DualObj
        AutoTest --> Generators
        AutoTest --> TestRunners
    end
    
    subgraph "Test Execution"
        TestCase["Test Case"]
        Eager["Eager Mode Test"]
        Graph["Graph Mode Test"]
        
        TestCase --> Eager
        TestCase --> Graph
    end
    
    subgraph "Validation"
        PyTorch["PyTorch Result"]
        OneFlow["OneFlow Result"]
        Compare["Result Comparison"]
        
        PyTorch --> Compare
        OneFlow --> Compare
    end
    
    AutoTest --> TestCase
    DualObj --> PyTorch
    DualObj --> OneFlow
    Compare --> TestCase
```

Sources:
- [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py]()
- [python/oneflow/test_utils/automated_test_util/generators.py]()

## The Dual Object System

The core of OneFlow's testing framework is the Dual Object system, which simultaneously tracks and manipulates PyTorch and OneFlow tensors to enable direct comparison between the two frameworks.

```mermaid
classDiagram
    class DualObject {
        +name: string
        +pytorch: Tensor
        +oneflow: Tensor
        +__init__(name, pytorch, oneflow)
        +__call__(*args, **kwargs)
        +__getattr__(name)
    }
    
    class GetDualObject {
        +__call__(name, pytorch, oneflow)
    }
    
    DualObject -- GetDualObject: creates
```

When a DualObject method is called, it executes the same operation on both the PyTorch and OneFlow tensors and returns a new DualObject containing the results.

### Execution Flow

```mermaid
sequenceDiagram
    participant Test as Test Case
    participant Dual as DualObject
    participant PT as PyTorch
    participant OF as OneFlow
    participant Comp as Comparator
    
    Test->>Dual: Create DualObject(tensor_data)
    Dual->>PT: Create PyTorch tensor
    Dual->>OF: Create OneFlow tensor
    Dual-->>Test: Return DualObject
    
    Test->>Dual: Call operation (e.g., add)
    Dual->>PT: Execute operation
    Dual->>OF: Execute operation
    
    alt PyTorch error
        PT-->>Dual: Raise error
        alt OneFlow also errors
            OF-->>Dual: Raise error
            Dual-->>Test: Report compatible errors
        else OneFlow succeeds
            OF-->>Dual: Return result
            Dual-->>Test: Report PyTorch error, OneFlow success
        end
    else PyTorch succeeds
        PT-->>Dual: Return result
        OF-->>Dual: Return result
        Dual->>Comp: Compare results
        Comp-->>Dual: Comparison result
        Dual-->>Test: Return new DualObject with results
    end
```

Sources:
- [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py:995-1046]() - DualObject class
- [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py:783-875]() - GetDualObject function
- [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py:656-778]() - get_pytorch_oneflow_res function

## Test Generators

OneFlow's testing framework includes a comprehensive set of generators for creating test inputs with different configurations:

```mermaid
graph TD
    subgraph "Test Generators"
        GenBase["generator Base Class"]
        
        RandomTensor["random_pytorch_tensor"]
        RandomDtype["random_pytorch_dtype"]
        RandomDevice["random_device"]
        RandomPlacement["random_placement"]
        RandomSBP["random_sbp"]
        
        GenBase --> RandomTensor
        GenBase --> RandomDtype
        GenBase --> RandomDevice
        GenBase --> RandomPlacement
        GenBase --> RandomSBP
    end
    
    subgraph "Test Case"
        TestInput["Test Input Creation"]
        
        RandomTensor --> TestInput
        RandomDtype --> TestInput
        RandomDevice --> TestInput
        RandomPlacement --> TestInput
        RandomSBP --> TestInput
    end
```

### Generator Types

| Generator Type | Purpose | Example |
|----------------|---------|---------|
| `random_pytorch_tensor` | Creates tensors with random shapes and values | `random_tensor(ndim=3, dim0=4, dim1=2, dim2=3)` |
| `random_pytorch_dtype` | Selects a random data type | `random_dtype(["float", "int"])` |
| `random_device` | Chooses a random device (CPU/CUDA) | `random_device()` |
| `random_placement` | Creates a random device placement | `random_placement()` |
| `random_sbp` | Creates a random SBP configuration | `random_sbp()` |

Sources:
- [python/oneflow/test_utils/automated_test_util/generators.py:83-147]() - Base generator class
- [python/oneflow/test_utils/automated_test_util/generators.py:287-390]() - random_pytorch_tensor
- [python/oneflow/test_utils/automated_test_util/generators.py:425-467]() - random_pytorch_dtype

## The Autotest Decorator

The `autotest` decorator is a key component that simplifies writing tests by automating the process of:
1. Creating random test inputs
2. Running the same operation on both PyTorch and OneFlow
3. Comparing the results
4. Testing in both eager and graph modes (if enabled)

```python
@autotest(n=5, auto_backward=True, check_graph=True, include_complex=True)
def test_add_with_alpha(test_case):
    device = random_device()
    x1 = random_tensor(2, 2, 3).to(device)
    x2 = random_tensor(2, 2, 3).to(device)
    y = random_tensor(2, 2, 3).to(device)
    s = random().to(float)
    alpha = random().to(float)
    z1 = torch.add(x1, y, alpha=alpha)
    return z1
```

In this example, the test will be run 5 times with different random inputs, testing both forward and backward passes, in both eager and graph modes, and including complex number support.

Sources:
- [python/oneflow/test/modules/test_add.py:192-229]() - Example autotest usage
- [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py:539-607]() - oneflow_eager_run_with_graph_check

## Testing Eager and Graph Modes

The framework supports testing in both eager execution mode (default) and graph execution mode, ensuring that operations behave correctly in both scenarios.

```mermaid
graph TD
    subgraph "Test Framework"
        TestCase["Test Case"]
        AutoTest["Autotest Decorator"]
        
        TestCase --> AutoTest
    end
    
    subgraph "Execution Modes"
        EagerTest["Eager Mode Test"]
        GraphTest["Graph Mode Test"]
        
        AutoTest --> EagerTest
        AutoTest --> GraphTest
    end
    
    subgraph "Eager Execution"
        EagerFunc["get_oneflow_eager_res"]
        EagerResult["OneFlow Eager Result"]
        
        EagerTest --> EagerFunc
        EagerFunc --> EagerResult
    end
    
    subgraph "Graph Execution"
        ModuleGraph["get_module_graph_test"]
        FunctionalGraph["get_functional_graph_res"]
        TensorGraph["get_tensor_graph_res"]
        GraphResult["OneFlow Graph Result"]
        
        GraphTest --> ModuleGraph
        GraphTest --> FunctionalGraph
        GraphTest --> TensorGraph
        
        ModuleGraph --> GraphResult
        FunctionalGraph --> GraphResult
        TensorGraph --> GraphResult
    end
    
    subgraph "Validation"
        Compare["check_eager_graph_tensor"]
        
        EagerResult --> Compare
        GraphResult --> Compare
    end
```

### Types of Graph Tests

The framework provides different functions for testing different types of operations in graph mode:

| Function | Purpose |
|----------|---------|
| `get_module_graph_test` | Tests nn.Module operations in graph mode |
| `get_functional_graph_res` | Tests functional operations in graph mode |
| `get_tensor_graph_res` | Tests tensor methods in graph mode |

### Result Comparison

After executing operations in both eager and graph modes, the results are compared using the `check_eager_graph_tensor` function, which ensures that the operations produce consistent results regardless of execution mode.

Sources:
- [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py:244-257]() - check_eager_graph_tensor
- [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py:511-522]() - get_oneflow_eager_res
- [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py:318-361]() - get_module_graph_test
- [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py:375-465]() - get_functional_graph_res
- [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py:470-508]() - get_tensor_graph_res

## Writing Tests with the Framework

### Standard Test Module Structure

Test modules in OneFlow typically follow this structure:

```python
@flow.unittest.skip_unless_1n1d()  # Run only in single-node, single-device environment
class TestAddModule(flow.unittest.TestCase):
    # Manual test cases for specific behaviors
    def test_add(test_case):
        arg_dict = OrderedDict()
        arg_dict["test_fun"] = [_test_add_forward, _test_add_backward, _test_inplace_add]
        arg_dict["shape"] = [(2, 3), (2, 3, 4), (2, 3, 4, 5)]
        arg_dict["device"] = ["cpu", "cuda"]
        for arg in GenArgList(arg_dict):
            arg[0](test_case, *arg[1:])
    
    # Automated test cases using autotest decorator
    @autotest(n=10, include_complex=True)
    def test_0_size_add(test_case):
        device = random_device()
        x = random_tensor(2, 0, 3).to(device)
        y = random_tensor(2, 1, 3).to(device)
        out = x + y
        return out
    
    # Profile decorator for performance testing
    @profile(torch.add)
    def profile_add(test_case):
        torch.add(torch.ones(100), 20)
        torch.add(torch.ones(100), torch.ones(100, 1), alpha=10)
```

### Best Practices for Writing Tests

1. **Use the `autotest` decorator** for comprehensive testing against PyTorch
2. **Test special cases explicitly**:
   - Zero-sized tensors
   - Scalar operations
   - Different data types
   - Broadcasting
   - In-place operations
3. **Test both CPU and CUDA devices** when applicable
4. **Test both eager and graph modes** using `check_graph=True`
5. **Test backward pass** using `auto_backward=True`
6. **Test complex number support** using `include_complex=True`
7. **Use random generators** to create diverse test inputs

Sources:
- [python/oneflow/test/modules/test_add.py:178-198]() - Test module structure
- [python/oneflow/test/modules/test_add.py:193-199]() - autotest with zero-sized tensor
- [python/oneflow/test/modules/test_add.py:277-281]() - profile decorator

## Additional Testing Components

### Test Utilities

OneFlow provides various utility functions for common testing operations:

```python
# Generate cartesian product of test arguments
arg_dict = OrderedDict()
arg_dict["shape"] = [(2, 3), (2, 3, 4)]
arg_dict["device"] = ["cpu", "cuda"]
for arg in GenArgList(arg_dict):
    _test_function(test_case, *arg)

# Convert between data types
flow_type = type_name_to_flow_type["float32"]  # Returns flow.float32
np_type = type_name_to_np_type["float32"]  # Returns np.float32
```

### Tensor Processor for Type Handling

The tensor processor system helps handle type promotions and conversions during testing:

```mermaid
graph TD
    subgraph "Tensor Processing"
        Processor["TensorProcessor"]
        Layout["TensorLayoutProcessor"]
        AutoCast["TensorAutoCastProcessor"]
        
        Processor -->|"PromoteInputsToCommonDtype()"| CommonDtype["Common Dtype Promotion"]
        Processor -->|"PromoteIntegerInputsToFloatDtype()"| IntToFloat["Integer to Float Conversion"]
        Layout -->|"Apply()"| Contiguous["Ensure Contiguous Tensors"]
        AutoCast -->|"Apply()"| MixedPrecision["Mixed Precision Conversion"]
    end
```

Sources:
- [python/oneflow/test_utils/test_util.py:28-46]() - GenCartesianProduct and GenArgList
- [python/oneflow/test_utils/test_util.py:64-78]() - type_name_to_flow_type
- [oneflow/core/functional/tensor_processor.cpp:67-142]() - TensorProcessor implementation
- [oneflow/core/functional/tensor_processor.h:34-59]() - TensorProcessor class definition

## Running Tests

Tests in OneFlow can be run using the standard Python unittest framework:

```bash
# Run a specific test module
python -m oneflow.test.modules.test_add

# Run a specific test case
python -m oneflow.test.modules.test_add TestAddModule.test_0_size_add

# Run all tests
python -m oneflow.test
```

For more comprehensive testing, OneFlow's CI/CD pipeline runs tests across different platforms, devices, and configurations to ensure compatibility and correctness.

Sources:
- [python/oneflow/test/modules/test_add.py:301-302]() - unittest.main() call

---

# Page: Environment Setup

# Environment Setup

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
- [docs/source/cuda.rst](docs/source/cuda.rst)
- [docs/source/environment_variables.rst](docs/source/environment_variables.rst)
- [docs/source/troubleshooting.md](docs/source/troubleshooting.md)
- [oneflow/api/python/env/env.cpp](oneflow/api/python/env/env.cpp)
- [oneflow/api/python/env/env.h](oneflow/api/python/env/env.h)
- [oneflow/api/python/framework/random_generator.cpp](oneflow/api/python/framework/random_generator.cpp)
- [oneflow/core/framework/random_generator.cpp](oneflow/core/framework/random_generator.cpp)
- [oneflow/core/framework/random_generator.h](oneflow/core/framework/random_generator.h)
- [oneflow/core/job/env.proto](oneflow/core/job/env.proto)
- [oneflow/core/job/env_global_objects_scope.cpp](oneflow/core/job/env_global_objects_scope.cpp)
- [oneflow/core/job/env_global_objects_scope.h](oneflow/core/job/env_global_objects_scope.h)
- [oneflow/core/job/graph_scope_vars.cpp](oneflow/core/job/graph_scope_vars.cpp)
- [oneflow/core/job/graph_scope_vars.h](oneflow/core/job/graph_scope_vars.h)
- [oneflow/ir/oneflow-lite/schemas/install_flatcc.cmake](oneflow/ir/oneflow-lite/schemas/install_flatcc.cmake)
- [oneflow/user/kernels/distributions/distribution_template_util.cuh](oneflow/user/kernels/distributions/distribution_template_util.cuh)
- [oneflow/user/kernels/random_mask_generator.cpp](oneflow/user/kernels/random_mask_generator.cpp)
- [oneflow/user/kernels/random_mask_generator.cu](oneflow/user/kernels/random_mask_generator.cu)
- [oneflow/user/kernels/random_seed_util.cpp](oneflow/user/kernels/random_seed_util.cpp)
- [oneflow/user/kernels/random_seed_util.h](oneflow/user/kernels/random_seed_util.h)
- [python/oneflow/__main__.py](python/oneflow/__main__.py)
- [python/oneflow/cuda/__init__.py](python/oneflow/cuda/__init__.py)
- [python/oneflow/cuda/_utils.py](python/oneflow/cuda/_utils.py)
- [python/oneflow/cuda/random.py](python/oneflow/cuda/random.py)
- [python/oneflow/framework/generator.py](python/oneflow/framework/generator.py)
- [python/oneflow/test/graph/test_graph_normal_inplace.py](python/oneflow/test/graph/test_graph_normal_inplace.py)
- [python/oneflow/test/misc/test_env_cuda.py](python/oneflow/test/misc/test_env_cuda.py)
- [python/oneflow/test/modules/test_generator.py](python/oneflow/test/modules/test_generator.py)
- [tools/clean_generated_api.py](tools/clean_generated_api.py)
- [tools/create_pip_index.py](tools/create_pip_index.py)
- [tools/generate_header_list.py](tools/generate_header_list.py)
- [tools/generate_pip_version.py](tools/generate_pip_version.py)
- [tools/oneflow-tblgen/CMakeLists.txt](tools/oneflow-tblgen/CMakeLists.txt)
- [tools/oneflow-tblgen/op_schema_emitter.cpp](tools/oneflow-tblgen/op_schema_emitter.cpp)

</details>



This document explains how to set up a development environment for OneFlow. It covers system requirements, installing dependencies, building from source, configuration options, and common troubleshooting steps. For information on using OneFlow after installation, refer to the [Overview](#1) page.

## System Requirements

OneFlow development requires the following environment:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux (primary development platform) |
| Python Version | 3.7, 3.8, 3.9, 3.10, 3.11 |
| C++ Compiler | At least GCC 9+, Clang 5+, or Apple Clang 12+ |
| CUDA (optional) | CUDA Toolkit 10.0+ and NVIDIA driver 440.33+ |
| CUDA Architecture | Compute capability 6.0 or higher |
| CMake | 3.18.0 or newer |

Sources: [CMakeLists.txt:85-101](), [README.md:24-34]()

## Development Environment Setup Process

The following diagram illustrates the development environment setup process for OneFlow:

```mermaid
flowchart TD
    subgraph "Prerequisites"
        SystemReqs["System Requirements"]
        SystemDeps["System Dependencies"]
        CompilerTools["Compiler & Build Tools"]
    end
    
    subgraph "Setup Process"
        Clone["Clone Repository\ngit clone https://github.com/Oneflow-Inc/oneflow.git"]
        CreateBuild["Create Build Directory\nmkdir build && cd build"]
        CMake["Configure with CMake\ncmake .."]
        Build["Build\ncmake --build . -j$(nproc)"]
        Source["Source Environment\nsource source.sh"]
        Test["Test Installation\npython3 -m oneflow --doctor"]
    end
    
    subgraph "Configuration Options"
        CudaConfig["CUDA Configuration\n-DBUILD_CUDA=ON/OFF"]
        PythonConfig["Python Configuration\n-DBUILD_PYTHON=ON"]
        ThirdPartyConfig["Third-party Mirrors\n-DTHIRD_PARTY_MIRROR=aliyun"]
        BuildType["Build Type\n-DCMAKE_BUILD_TYPE=Release"]
    end
    
    SystemReqs --> Clone
    SystemDeps --> Clone
    CompilerTools --> Clone
    
    Clone --> CreateBuild
    CreateBuild --> CMake
    CudaConfig --> CMake
    PythonConfig --> CMake
    ThirdPartyConfig --> CMake
    BuildType --> CMake
    CMake --> Build
    Build --> Source
    Source --> Test
```

Sources: [README.md:77-164](), [CMakeLists.txt:1-41]()

## Environment Setup Options

### Method 1: Using Docker (Recommended)

OneFlow provides pre-built Docker images with all dependencies included:

```bash
docker pull oneflowinc/oneflow:nightly-cuda11.8
```

This approach provides a consistent environment with all dependencies pre-installed.

Sources: [README.md:39-42](), [.github/workflows/test.yml:572]()

### Method 2: Native Installation

#### Installing System Dependencies

On Ubuntu:

```bash
apt install -y libopenblas-dev nasm g++ gcc python3-pip cmake autoconf libtool
```

For CUDA development, you also need the NVIDIA CUDA Toolkit and driver installed on your system.

Sources: [README.md:101-102]()

#### Dependency Management Options

1. **Package Manager**: Install dependencies via system package manager
2. **Conda Environment**: Use the official OneFlow conda environment
3. **Docker Container**: Use pre-built Docker image

```bash
# Option 2: Using OneFlow's conda environment
git clone https://github.com/Oneflow-Inc/conda-env
# Use one of the environment YAML files depending on your compiler preference
```

Sources: [README.md:103-106](), [.github/workflows/simple.yml:242-264]()

## Building OneFlow from Source

### Obtaining the Source Code

```bash
# Option 1: From GitHub
git clone https://github.com/Oneflow-Inc/oneflow.git

# Option 2: Download from Aliyun (Faster in China)
curl https://oneflow-public.oss-cn-beijing.aliyuncs.com/oneflow-src.zip -o oneflow-src.zip
unzip oneflow-src.zip
```

Sources: [README.md:83-92]()

### Build Configuration

Create a build directory and configure the project:

```bash
mkdir build
cd build
```

#### For CPU-only Build:

```bash
# If you're in China
cmake .. -C ../cmake/caches/cn/cpu.cmake

# If you're not in China
cmake .. -C ../cmake/caches/international/cpu.cmake 
```

#### For CUDA-enabled Build:

```bash
# If you're in China
cmake .. -C ../cmake/caches/cn/cuda.cmake -DCMAKE_CUDA_ARCHITECTURES=80 \
         -DCUDA_TOOLKIT_ROOT_DIR=/usr/local/cuda -DCUDNN_ROOT_DIR=/usr/local/cudnn

# If you're not in China
cmake .. -C ../cmake/caches/international/cuda.cmake -DCMAKE_CUDA_ARCHITECTURES=80 \
         -DCUDA_TOOLKIT_ROOT_DIR=/usr/local/cuda -DCUDNN_ROOT_DIR=/usr/local/cudnn
```

Sources: [README.md:114-142]()

### Build Process

Compile OneFlow with multiple cores:

```bash
cmake --build . -j$(nproc)
```

Add OneFlow to your Python path:

```bash
source source.sh
```

Verify the installation:

```bash
python3 -m oneflow --doctor
```

Sources: [README.md:145-162]()

## Build System Components

The following diagram shows the components of OneFlow's build system:

```mermaid
flowchart TD
    subgraph "CMake Configuration"
        MainCMake["CMakeLists.txt\nMain project configuration"]
        OneflowCMake["cmake/oneflow.cmake\nOneFlow target configuration"]
        ThirdPartyCMake["cmake/third_party.cmake\nThird-party dependencies"]
        PlatformCMake["cmake/platform.cmake\nPlatform-specific settings"]
        CachesDir["cmake/caches/\nPreconfigured settings"]
    end
    
    subgraph "Third-Party Dependencies"
        Protobuf["Protobuf"]
        GRPC["gRPC"]
        CUDA["CUDA Components"]
        NCCL["NCCL"]
        CUDNN["cuDNN"]
        OpenBLAS["OpenBLAS"]
        Eigen["Eigen"]
        ZLIB["zlib"]
        GoogleTest["GoogleTest"]
        GLOG["glog"]
        OpenCV["OpenCV"]
    end
    
    subgraph "Build Outputs"
        LibOneFlow["liboneflow\nC++ library"]
        OneFlowPython["oneflow\nPython module"]
        Tests["Test executables"]
    end
    
    MainCMake --> |includes| OneflowCMake
    MainCMake --> |includes| ThirdPartyCMake
    MainCMake --> |includes| PlatformCMake
    MainCMake --> |uses| CachesDir
    
    ThirdPartyCMake --> Protobuf
    ThirdPartyCMake --> GRPC
    ThirdPartyCMake --> CUDA
    ThirdPartyCMake --> NCCL
    ThirdPartyCMake --> CUDNN
    ThirdPartyCMake --> OpenBLAS
    ThirdPartyCMake --> Eigen
    ThirdPartyCMake --> ZLIB
    ThirdPartyCMake --> GoogleTest
    ThirdPartyCMake --> GLOG
    ThirdPartyCMake --> OpenCV
    
    OneflowCMake --> LibOneFlow
    OneflowCMake --> OneFlowPython
    OneflowCMake --> Tests
    
    Protobuf --> LibOneFlow
    GRPC --> LibOneFlow
    CUDA --> LibOneFlow
    NCCL --> LibOneFlow
    CUDNN --> LibOneFlow
    OpenBLAS --> LibOneFlow
    Eigen --> LibOneFlow
    ZLIB --> LibOneFlow
    GLOG --> LibOneFlow
    OpenCV --> LibOneFlow
    GoogleTest --> Tests
```

Sources: [CMakeLists.txt:217-232](), [cmake/third_party.cmake:1-70](), [cmake/oneflow.cmake:1-50]()

## CMake Build Options

These are the common configuration options available when building OneFlow:

| Option | Description | Default |
|--------|-------------|---------|
| `BUILD_CUDA` | Enable CUDA support | ON |
| `BUILD_PYTHON` | Build Python API | ON |
| `BUILD_CPP_API` | Build C++ API (beta) | OFF |
| `BUILD_RDMA` | Enable RDMA support | OFF |
| `BUILD_TESTING` | Build tests | OFF |
| `WITH_ONEDNN` | Include Intel oneDNN library | ON |
| `WITH_MLIR` | Include MLIR support | OFF |
| `THIRD_PARTY_MIRROR` | Mirror for third-party downloads (e.g., "aliyun") | "" |
| `CMAKE_BUILD_TYPE` | Build type (Debug, Release, RelWithDebInfo) | "Release" |
| `CMAKE_CUDA_ARCHITECTURES` | CUDA architectures to compile for | Varies |

Sources: [CMakeLists.txt:8-53](), [README.md:118-142]()

## Runtime Environment Initialization

The diagram below shows the initialization process of OneFlow's runtime environment:

```mermaid
flowchart TD
    subgraph "Environment Initialization"
        EnvProto["EnvProto\nEnvironment Configuration"]
        EnvScope["EnvGlobalObjectsScope\nEnvironment Lifecycle"]
        Init["Init Method\nInitialization Logic"]
    end
    
    subgraph "Core Services"
        Logging["Logging System"]
        RpcManager["RPC Manager\nCommunication Infrastructure"]
        ResourceDesc["ResourceDesc\nResource Description"]
        HardwareManager["NodeDeviceDescriptorManager\nHardware Discovery"]
        DeviceRegistry["DeviceManagerRegistry\nDevice Abstraction"]
        ThreadPool["ThreadPool\nParallel Execution"]
        VirtualMachine["VirtualMachineScope\nVM Runtime"]
        CommNet["CommNet\nNetwork Communication"]
    end
    
    subgraph "Extension Services"
        RDMAInitialization["RDMA Initialization\nOptional High-speed Network"]
        CudaServices["CUDA Services\nGPU Support"]
    end
    
    EnvProto --> EnvScope
    EnvScope --> Init
    
    Init --> Logging
    Init --> RpcManager
    Init --> ResourceDesc
    Init --> HardwareManager
    Init --> DeviceRegistry
    Init --> ThreadPool
    Init --> VirtualMachine
    Init --> CommNet
    
    RDMAInitialization -.- DeviceRegistry
    CudaServices -.- DeviceRegistry
```

Sources: [oneflow/core/job/env_global_objects_scope.cpp:139-233]()

## Environment Variables

OneFlow's behavior can be controlled through various environment variables:

| Environment Variable | Description | Default |
|----------------------|-------------|---------|
| `ONEFLOW_TEST_DEVICE_NUMS` | Number of devices to use for testing | System dependent |
| `ONEFLOW_TEST_CPU_ONLY` | Force CPU-only execution for testing | Not set |
| `ONEFLOW_KERNEL_DISABLE_BLOB_ACCESS_CHECKER` | Disable blob access checking | true |
| `ONEFLOW_THREAD_ENABLE_LOCAL_MESSAGE_QUEUE` | Enable local message queue for threads | Not set |
| `ONEFLOW_DEBUG_KERNEL_SYNC_CHECK` | Enable kernel synchronization checks (impacts performance) | false |
| `OMP_NUM_THREADS` | Control number of OpenMP threads | Auto-calculated |
| `ONEFLOW_MLIR_ENABLE_ROUND_TRIP` | Enable MLIR round-trip conversion | Not set |
| `ONEFLOW_MLIR_PREFER_NHWC` | Prefer NHWC layout in MLIR | Not set |
| `ONEFLOW_MLIR_ENABLE_INFERENCE_OPTIMIZATION` | Enable MLIR inference optimization | Not set |

Sources: [oneflow/core/job/env_global_objects_scope.cpp:91-110](), [.github/workflows/test.yml:15-28]()

## CUDA Environment Management

OneFlow provides a Python API for managing CUDA devices:

```python
import oneflow as flow

# Check CUDA availability
if flow.cuda.is_available():
    # Get the number of CUDA devices
    device_count = flow.cuda.device_count()
    
    # Get the current device
    current_device = flow.cuda.current_device()
    
    # Set the current device
    flow.cuda.set_device(0)
    
    # Get device properties
    props = flow.cuda.get_device_properties(0)
    
    # Synchronize the current device
    flow.cuda.synchronize()
```

Sources: [python/oneflow/cuda/__init__.py:26-57](), [oneflow/api/python/env/env.cpp:38-109]()

## Troubleshooting Common Issues

### Build Issues

| Problem | Solution |
|---------|----------|
| 'libunwind.h' not found | Add CMake argument `-DWITH_UNWIND=OFF` or install libunwind |
| Failed to compile `.cu` files | Ensure CUDA toolkit and driver versions are compatible. Check for library conflicts if using conda |
| CUDA driver version insufficient | Upgrade NVIDIA driver to version 440.33 or later |
| `CUDNN_STATUS_NOT_INITIALIZED` error | Upgrade NVIDIA driver; check CUDA compatibility |
| Compiler errors related to C++11 ABI | Check if your compiler supports C++11 ABI and adjust `-DUSE_CXX11_ABI` accordingly |

### Runtime Issues

| Problem | Solution |
|---------|----------|
| Memory allocation errors | Reduce batch size or model size |
| CUDA out of memory | Reduce memory usage or use memory optimization options |
| RDMA initialization failures | Check InfiniBand configuration and device availability |
| Core dump during initialization | Check driver compatibility and environment configuration |

Sources: [docs/source/troubleshooting.md:1-19]()

## Using Environment-Aware Features

### Random Number Generation

OneFlow provides device-aware random number generators:

```python
# Create a device-specific generator
cpu_gen = flow.Generator(device="cpu")
cuda_gen = flow.Generator(device="cuda")  # If CUDA is available

# Set seed for reproducibility
cpu_gen.manual_seed(42)

# Use the generator for operations
x = flow.randn(10, 10, generator=cpu_gen)
```

Sources: [python/oneflow/test/modules/test_generator.py:26-42](), [oneflow/core/framework/random_generator.cpp:38-44]()

## Additional Resources

- For detailed API documentation, refer to the official OneFlow documentation
- For CUDA-specific functionality, see the `oneflow.cuda` module documentation
- For troubleshooting build issues, see the troubleshooting guide in the OneFlow repository

Sources: [docs/source/cuda.rst:1-57](), [docs/source/troubleshooting.md:1-25]()