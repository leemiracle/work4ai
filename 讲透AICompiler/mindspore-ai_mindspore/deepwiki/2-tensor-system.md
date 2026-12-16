<!-- source: DeepWiki mcp.deepwiki.com · repo mindspore-ai/mindspore · page 2 Tensor System · fetched 2026-11-17 -->

# Tensor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jenkins/check/config/filter_cppcheck.txt](.jenkins/check/config/filter_cppcheck.txt)
- [.jenkins/check/config/filter_cpplint.txt](.jenkins/check/config/filter_cpplint.txt)
- [.jenkins/check/config/filter_pylint.txt](.jenkins/check/config/filter_pylint.txt)
- [.jenkins/check/config/whitelizard.txt](.jenkins/check/config/whitelizard.txt)
- [docs/api/api_python/mindspore.ops.primitive.rst](docs/api/api_python/mindspore.ops.primitive.rst)
- [docs/api/api_python/mindspore.ops.rst](docs/api/api_python/mindspore.ops.rst)
- [docs/api/api_python/mindspore/mindspore.Tensor.rst](docs/api/api_python/mindspore/mindspore.Tensor.rst)
- [docs/api/api_python/nn/mindspore.nn.CTCLoss.rst](docs/api/api_python/nn/mindspore.nn.CTCLoss.rst)
- [docs/api/api_python/ops/mindspore.ops.func_ctc_loss.rst](docs/api/api_python/ops/mindspore.ops.func_ctc_loss.rst)
- [docs/api/api_python_en/Tensor_list.rst](docs/api/api_python_en/Tensor_list.rst)
- [docs/api/api_python_en/mindspore.ops.primitive.rst](docs/api/api_python_en/mindspore.ops.primitive.rst)
- [docs/api/api_python_en/mindspore.ops.rst](docs/api/api_python_en/mindspore.ops.rst)
- [mindspore/ccsrc/include/backend/mbuf_device_address.h](mindspore/ccsrc/include/backend/mbuf_device_address.h)
- [mindspore/ccsrc/include/common/utils/utils.h](mindspore/ccsrc/include/common/utils/utils.h)
- [mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_ops/CMakeLists.txt](mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_ops/CMakeLists.txt)
- [mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_util.h](mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_util.h)
- [mindspore/ccsrc/pybind_api/ir/tensor_py.cc](mindspore/ccsrc/pybind_api/ir/tensor_py.cc)
- [mindspore/ccsrc/pybind_api/ir/tensor_py.h](mindspore/ccsrc/pybind_api/ir/tensor_py.h)
- [mindspore/core/abstract/ops/infer_functions.cc](mindspore/core/abstract/ops/infer_functions.cc)
- [mindspore/core/abstract/ops/infer_functions.h](mindspore/core/abstract/ops/infer_functions.h)
- [mindspore/core/abstract/ops/prim_arrays.cc](mindspore/core/abstract/ops/prim_arrays.cc)
- [mindspore/core/abstract/ops/prim_nn.cc](mindspore/core/abstract/ops/prim_nn.cc)
- [mindspore/core/abstract/ops/prim_others.cc](mindspore/core/abstract/ops/prim_others.cc)
- [mindspore/core/abstract/ops/primitive_infer_map.cc](mindspore/core/abstract/ops/primitive_infer_map.cc)
- [mindspore/core/ir/meta_tensor.cc](mindspore/core/ir/meta_tensor.cc)
- [mindspore/core/ir/meta_tensor.h](mindspore/core/ir/meta_tensor.h)
- [mindspore/core/ir/tensor.cc](mindspore/core/ir/tensor.cc)
- [mindspore/core/ir/tensor.h](mindspore/core/ir/tensor.h)
- [mindspore/core/ops/op_name.h](mindspore/core/ops/op_name.h)
- [mindspore/python/mindspore/_checkparam.py](mindspore/python/mindspore/_checkparam.py)
- [mindspore/python/mindspore/_extends/parse/standard_method.py](mindspore/python/mindspore/_extends/parse/standard_method.py)
- [mindspore/python/mindspore/common/tensor.py](mindspore/python/mindspore/common/tensor.py)
- [mindspore/python/mindspore/nn/layer/activation.py](mindspore/python/mindspore/nn/layer/activation.py)
- [mindspore/python/mindspore/nn/loss/__init__.py](mindspore/python/mindspore/nn/loss/__init__.py)
- [mindspore/python/mindspore/nn/loss/loss.py](mindspore/python/mindspore/nn/loss/loss.py)
- [mindspore/python/mindspore/ops/_grad_experimental/grad_math_ops.py](mindspore/python/mindspore/ops/_grad_experimental/grad_math_ops.py)
- [mindspore/python/mindspore/ops/_grad_experimental/grad_nn_ops.py](mindspore/python/mindspore/ops/_grad_experimental/grad_nn_ops.py)
- [mindspore/python/mindspore/ops/_op_impl/aicpu/__init__.py](mindspore/python/mindspore/ops/_op_impl/aicpu/__init__.py)
- [mindspore/python/mindspore/ops/function/__init__.py](mindspore/python/mindspore/ops/function/__init__.py)
- [mindspore/python/mindspore/ops/function/array_func.py](mindspore/python/mindspore/ops/function/array_func.py)
- [mindspore/python/mindspore/ops/function/math_func.py](mindspore/python/mindspore/ops/function/math_func.py)
- [mindspore/python/mindspore/ops/function/nn_func.py](mindspore/python/mindspore/ops/function/nn_func.py)
- [mindspore/python/mindspore/ops/functional.py](mindspore/python/mindspore/ops/functional.py)
- [mindspore/python/mindspore/ops/operations/__init__.py](mindspore/python/mindspore/ops/operations/__init__.py)
- [mindspore/python/mindspore/ops/operations/_grad_ops.py](mindspore/python/mindspore/ops/operations/_grad_ops.py)
- [mindspore/python/mindspore/ops/operations/array_ops.py](mindspore/python/mindspore/ops/operations/array_ops.py)
- [mindspore/python/mindspore/ops/operations/math_ops.py](mindspore/python/mindspore/ops/operations/math_ops.py)
- [mindspore/python/mindspore/ops/operations/nn_ops.py](mindspore/python/mindspore/ops/operations/nn_ops.py)
- [tests/st/nn/test_ctc_loss.py](tests/st/nn/test_ctc_loss.py)
- [tests/st/ops/ascend/test_tbe_ops/test_dropout.py](tests/st/ops/ascend/test_tbe_ops/test_dropout.py)
- [tests/st/ops/cpu/test_dot_op.py](tests/st/ops/cpu/test_dot_op.py)
- [tests/ut/cpp/ir/meta_tensor_test.cc](tests/ut/cpp/ir/meta_tensor_test.cc)
- [tests/ut/python/ir/test_flatten_tensors.py](tests/ut/python/ir/test_flatten_tensors.py)
- [tests/ut/python/ir/test_tensor.py](tests/ut/python/ir/test_tensor.py)
- [tests/ut/python/ir/test_tensor_py.py](tests/ut/python/ir/test_tensor_py.py)
- [tests/ut/python/mindir/test_mindir_export.py](tests/ut/python/mindir/test_mindir_export.py)
- [tests/ut/python/mindir/test_mindir_export_larger_than_2g.py](tests/ut/python/mindir/test_mindir_export_larger_than_2g.py)
- [tests/ut/python/nn/test_dynamic_lr.py](tests/ut/python/nn/test_dynamic_lr.py)
- [tests/ut/python/nn/test_loss.py](tests/ut/python/nn/test_loss.py)
- [tests/ut/python/nn/test_msssim.py](tests/ut/python/nn/test_msssim.py)
- [tests/ut/python/nn/test_nn_embedding.py](tests/ut/python/nn/test_nn_embedding.py)
- [tests/ut/python/nn/test_parameter.py](tests/ut/python/nn/test_parameter.py)
- [tests/ut/python/nn/test_psnr.py](tests/ut/python/nn/test_psnr.py)
- [tests/ut/python/nn/test_ssim.py](tests/ut/python/nn/test_ssim.py)
- [tests/ut/python/ops/test_filter.py](tests/ut/python/ops/test_filter.py)
- [tests/ut/python/ops/test_math_ops.py](tests/ut/python/ops/test_math_ops.py)
- [tests/ut/python/ops/test_nn_ops.py](tests/ut/python/ops/test_nn_ops.py)
- [tests/ut/python/ops/test_ops.py](tests/ut/python/ops/test_ops.py)
- [tests/ut/python/pynative_mode/ops/test_isinstance.py](tests/ut/python/pynative_mode/ops/test_isinstance.py)

</details>



The Tensor System is the core data structure foundation of MindSpore that represents and manipulates multi-dimensional arrays. This page describes the tensor classes, memory management, and operations available in MindSpore. For information about neural network building components, see [Neural Network Framework](#3).

## Core Tensor Classes

MindSpore provides several tensor classes to represent different types of data:

```mermaid
classDiagram
    class "Tensor" {
        +shape
        +dtype
        +init_data()
        +asnumpy()
        +astype()
        +assign_value()
    }
    
    class "MetaTensor" {
        +shape
        +dtype
    }
    
    class "Parameter" {
        +name
        +requires_grad
        +layerwise_parallel
    }
    
    class "CSRTensor" {
        +indptr
        +indices
        +values
        +shape
    }
    
    class "COOTensor" {
        +indices
        +values
        +shape
    }
    
    Tensor <|-- MetaTensor
    Tensor <|-- Parameter
    MetaTensor <|-- CSRTensor
    MetaTensor <|-- COOTensor
```

### Tensor Class

The core `Tensor` class is defined as a Python wrapper around a C++ implementation, providing a versatile data structure for numerical operations. Tensors can be created from various sources including Python native types, NumPy arrays, and other tensors.

```python
# Example of Tensor creation
import numpy as np
import mindspore as ms
from mindspore import Tensor

# From NumPy array
t1 = Tensor(np.zeros([1, 2, 3]), ms.float32)

# From scalar
t2 = Tensor(0.1)  # Default dtype: float32

# From list/tuple
t3 = Tensor([1, 2, 3])  # Default dtype: int64
```

Key attributes of the `Tensor` class:
- `shape`: Tuple representing dimensions of the tensor
- `dtype`: Data type of the tensor elements
- `size`: Total number of elements in the tensor

Key methods:
- `asnumpy()`: Convert tensor to NumPy array
- `astype()`: Convert tensor to a different data type
- `assign_value()`: Assign new values to the tensor

Sources: [mindspore/python/mindspore/common/tensor.py:115-276](), [mindspore/python/mindspore/common/tensor.py:206-270]()

### Parameter Class

The `Parameter` class extends `Tensor` to represent trainable parameters in neural networks. It adds additional properties for gradient calculation and parameter updates.

Key additional attributes:
- `name`: Parameter identifier
- `requires_grad`: Flag indicating whether gradients should be calculated
- `layerwise_parallel`: Flag indicating parallelization strategy

Sources: [mindspore/python/mindspore/common/tensor.py:115-125]()

### Sparse Tensor Types

MindSpore supports two main sparse tensor formats:

1. **CSRTensor** (Compressed Sparse Row): Efficient for row-based operations with three components:
   - `indptr`: Pointer array indicating where each row starts and ends
   - `indices`: Column indices for non-zero elements
   - `values`: Non-zero values

2. **COOTensor** (Coordinate Format): Stores coordinates of non-zero elements:
   - `indices`: 2D array containing coordinates of non-zero elements
   - `values`: Non-zero values

Sources: [mindspore/python/mindspore/common/tensor.py:33-34]()

## Tensor Creation and Memory Management

```mermaid
flowchart TD
    subgraph "Tensor Creation"
        A["Direct Initialization"] --> |"Tensor(data)"| B["Tensor Object"]
        C["From NumPy"] --> |"Tensor(np.array)"| B
        D["From Python Types"] --> |"Tensor(list/tuple/scalar)"| B
        E["Lazy Initialization"] --> |"Tensor(shape=..., init=...)"| B
        F["Constant Operators"] --> |"ops.ones/zeros/full"| B
    end
    
    subgraph "Memory Management"
        B --> G["TensorData"]
        G --> H["Device Memory"]
        G --> I["Host Memory"]
        J["sync_data"] --> K["Data Synchronization"]
        L["flush_from_cache"] --> K
    end
```

### Creation Methods

1. **Direct Initialization**:
   ```python
   tensor = Tensor(input_data, dtype=None)
   ```

2. **With Specified Shape and Type**:
   ```python
   tensor = Tensor(shape=(2, 3), dtype=ms.float32, init=One())
   ```

3. **From Factory Functions**:
   ```python
   tensor = ops.ones((2, 3), ms.float32)
   tensor = ops.zeros((2, 3), ms.float32)
   tensor = ops.full((2, 3), 1.0)
   ```

4. **From Ranges and Sequences**:
   ```python
   tensor = ops.arange(0, 10, 1)  # Create tensor with values [0, 1, ..., 9]
   ```

Sources: [mindspore/python/mindspore/common/tensor.py:208-270](), [mindspore/python/mindspore/ops/function/array_func.py:208-340]()

### Memory Management

Tensors in MindSpore manage memory for both the host (CPU) and device (GPU, Ascend, etc.). Key aspects include:

1. **Data Synchronization**: Data is synchronized between host and device memory when needed.
   ```python
   # Access numpy data (triggers sync to host)
   np_data = tensor.asnumpy()
   ```

2. **Lazy Initialization**: Parameters can be initialized lazily to optimize memory usage in distributed training.
   ```python
   param = Parameter(initializer=initializer, shape=shape, dtype=dtype)
   param.init_data()  # Explicit initialization when needed
   ```

3. **Memory Optimization**:
   - Copy-on-write semantics for tensor operations
   - Reference counting to manage memory lifecycle
   - Caching mechanisms for frequently used data

Sources: [mindspore/python/mindspore/common/tensor.py:315-322]()

## Tensor Operations

MindSpore provides a comprehensive set of operations for tensors, organized into different categories:

```mermaid
flowchart TD
    subgraph "Tensor Operations"
        direction LR
        A["MindSpore Tensor"] --> B["Math Operations"]
        A --> C["Array Operations"]
        A --> D["Neural Network Operations"]
        
        B --> B1["Arithmetic"]
        B --> B2["Advanced Math"]
        B --> B3["Reduction"]
        B --> B4["Linear Algebra"]
        
        C --> C1["Shape Operations"]
        C --> C2["Indexing & Slicing"]
        C --> C3["Concatenation & Splitting"]
        
        D --> D1["Activations"]
        D --> D2["Pooling"]
        D --> D3["Normalization"]
    end
```

### Mathematical Operations

Mathematical operations provide element-wise and tensor-level mathematical functions:

1. **Element-wise Arithmetic**:
   - Basic: `add`, `subtract`, `multiply`, `divide`
   - Advanced: `pow`, `sqrt`, `exp`, `log`

2. **Trigonometric Functions**:
   - Basic: `sin`, `cos`, `tan`
   - Inverse: `asin`, `acos`, `atan`
   - Hyperbolic: `sinh`, `cosh`, `tanh`

3. **Reduction Operations**:
   - `sum`, `mean`, `prod`, `min`, `max`
   - Example: `tensor.sum(axis=0)`

4. **Linear Algebra**:
   - `matmul`, `dot`, `norm`
   - Matrix decompositions: `cholesky`, `lu_solve`

Sources: [mindspore/python/mindspore/ops/function/math_func.py:97-440](), [mindspore/python/mindspore/ops/function/math_func.py:700-790]()

### Array Operations

Array operations manipulate the structure and layout of tensors:

1. **Shape Manipulation**:
   - `reshape`, `flatten`, `squeeze`, `expand_dims`
   - Example: `tensor.reshape(new_shape)`

2. **Indexing and Slicing**:
   - Standard Python indexing: `tensor[0, :, 1:5]`
   - Advanced indexing: `gather`, `gather_nd`

3. **Concatenation and Splitting**:
   - `concat`/`cat`, `stack`, `split`
   - Example: `ops.concat([tensor1, tensor2], axis=0)`

4. **Broadcasting and Tiling**:
   - `broadcast_to`, `tile`
   - Example: `ops.broadcast_to(tensor, (2, 3, 4))`

Sources: [mindspore/python/mindspore/ops/function/array_func.py:175-350](), [mindspore/python/mindspore/ops/function/array_func.py:600-700]()

### Neural Network Operations

These operations are specifically designed for neural network computations:

1. **Activation Functions**:
   - `relu`, `sigmoid`, `tanh`, `softmax`, `gelu`
   - Example: `ops.relu(tensor)`

2. **Pooling Operations**:
   - `max_pool2d`, `avg_pool2d`, `adaptive_avg_pool2d`
   - Example: `ops.max_pool2d(tensor, kernel_size=3, stride=1)`

3. **Normalization**:
   - `batch_norm`, `layer_norm`, `group_norm`
   - Example: `ops.layer_norm(tensor, normalized_shape)`

Sources: [mindspore/python/mindspore/ops/function/nn_func.py:109-199](), [mindspore/python/mindspore/ops/function/nn_func.py:400-450]()

## Tensor Interaction with Framework Components

```mermaid
flowchart TB
    A["Tensor"] --> B["Graph Compilation"]
    A --> C["Execution"]
    A --> D["Auto Differentiation"]
    
    B --> B1["MetaTensor"]
    B --> B2["Abstract Tensor"]
    B --> B3["Type Inference"]
    
    C --> C1["Device Memory Allocation"]
    C --> C2["Kernel Selection"]
    C --> C3["Operation Execution"]
    
    D --> D1["grad"]
    D --> D2["requires_grad"]
    D --> D3["retain_grad"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Integration with Graph Compilation

When used in Graph Mode:

1. **Abstract Type System**:
   - Tensors are abstracted during compilation to track shapes and types
   - MetaTensors store tensor metadata without actual data

2. **IR Conversion**:
   - Tensor operations are converted to graph nodes
   - Constant tensors may be folded during optimization

### Auto Differentiation

Tensors support automatic differentiation:

1. **Gradient Tracking**:
   - `requires_grad`: Controls whether gradients are calculated
   - `grad`: Stores gradient information

2. **Gradient APIs**:
   ```python
   # Setting up gradient tracking
   x = Tensor(np.array([1.0, 2.0]), ms.float32)
   x.set_requires_grad()
   ```

Sources: [mindspore/python/mindspore/common/tensor.py:280-285]()

### Example: Tensor Creation and Operations

Here's a comprehensive example showing tensor creation and operations:

```python
import mindspore as ms
from mindspore import Tensor, ops
import numpy as np

# Create tensors
x = Tensor(np.array([[1, 2], [3, 4]]), ms.float32)
y = Tensor(np.array([[5, 6], [7, 8]]), ms.float32)

# Mathematical operations
z = ops.add(x, y)  # Element-wise addition
w = ops.matmul(x, y)  # Matrix multiplication

# Shape operations
reshaped = ops.reshape(z, (4,))  # Reshape to 1D tensor
expanded = ops.expand_dims(reshaped, 0)  # Add dimension

# Reduction operations
sum_result = ops.sum(x, axis=0)  # Sum along first dimension
mean_result = ops.mean(y)  # Mean of all elements

# Neural network operations
relu_result = ops.relu(x)  # Apply ReLU activation
```

## Data Types

The Tensor System supports various data types, defined in `mindspore.dtype`:

| Category | Data Types |
|----------|------------|
| Integer | int8, int16, int32, int64, uint8, uint16, uint32, uint64 |
| Floating-point | float16, float32, float64, bfloat16 |
| Boolean | bool_ |
| Complex | complex64, complex128 |
| String | string |

Sources: [mindspore/python/mindspore/common/tensor.py:40-42](), [mindspore/python/mindspore/common/tensor.py:72-91]()

## Conclusion

The Tensor System provides the foundational data structure for all numerical computations in MindSpore. It offers comprehensive functionality for creating, manipulating and operating on multi-dimensional arrays across various devices and execution modes. The tensor system integrates deeply with other framework components, enabling efficient compilation, execution, and automatic differentiation.

---

