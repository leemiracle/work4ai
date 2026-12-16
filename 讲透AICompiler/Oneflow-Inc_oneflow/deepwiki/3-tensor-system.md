<!-- source: DeepWiki mcp.deepwiki.com · repo Oneflow-Inc/oneflow · page 3 Tensor System · fetched 2026-11-17 -->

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

