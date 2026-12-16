<!-- source: DeepWiki mcp.deepwiki.com · repo MegEngine/MegEngine · page 2 Core APIs · fetched 2026-11-17 -->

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

