<!-- source: DeepWiki mcp.deepwiki.com · repo chainer/chainer · page 5 ChainerX · fetched 2026-11-17 -->

# ChainerX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainerx/__init__.pyi](chainerx/__init__.pyi)
- [chainerx/_docs/array.py](chainerx/_docs/array.py)
- [chainerx/_docs/routines.py](chainerx/_docs/routines.py)
- [chainerx/linalg/__init__.pyi](chainerx/linalg/__init__.pyi)
- [chainerx_cc/chainerx/array.cc](chainerx_cc/chainerx/array.cc)
- [chainerx_cc/chainerx/array.h](chainerx_cc/chainerx/array.h)
- [chainerx_cc/chainerx/python/array.cc](chainerx_cc/chainerx/python/array.cc)
- [chainerx_cc/chainerx/python/routines.cc](chainerx_cc/chainerx/python/routines.cc)
- [chainerx_cc/chainerx/routines/loss.cc](chainerx_cc/chainerx/routines/loss.cc)
- [chainerx_cc/chainerx/routines/loss.h](chainerx_cc/chainerx/routines/loss.h)
- [docs/source/chainerx/reference/routines.rst](docs/source/chainerx/reference/routines.rst)
- [tests/chainerx_tests/unit_tests/routines_tests/test_loss.py](tests/chainerx_tests/unit_tests/routines_tests/test_loss.py)

</details>



ChainerX is the accelerated backend of Chainer, implemented primarily in C++ with Python bindings. It provides a high-performance array library with automatic differentiation capabilities, designed to enable efficient deep learning computations across different hardware platforms. For operations available in ChainerX, see [Array Operations in ChainerX](#5.1) and [Linear Algebra in ChainerX](#5.2).

## Overview

ChainerX serves as a low-level array computation library that powers Chainer's high-level neural network APIs. It focuses on performance and hardware abstraction while maintaining the define-by-run approach that Chainer is known for.

```mermaid
graph TB
    subgraph "ChainerX Architecture"
        A["Python Interface"]
        B["C++ Core Engine"]
        C["Device Abstraction"]
        D["Array Operations"]
        E["Automatic Differentiation"]
        
        A --> B
        B --> C
        B --> D
        B --> E
        
        C --> F["Native (CPU) Backend"]
        C --> G["CUDA (GPU) Backend"]
        
        D --> H["Math Operations"]
        D --> I["Neural Network Ops"]
        D --> J["Array Manipulation"]
        
        E --> K["Forward Recording"]
        E --> L["Backward Computation"]
    end
```

Sources:
- [chainerx_cc/chainerx/python/array.cc](chainerx_cc/chainerx/python/array.cc)
- [chainerx_cc/chainerx/python/routines.cc](chainerx_cc/chainerx/python/routines.cc)
- [chainerx/\_\_init\_\_.pyi](chainerx/__init__.pyi)

## Key Features

- **Performance**: Implemented in C++ for improved speed and efficiency
- **Hardware Abstraction**: Run the same code on CPU or GPU without changes
- **NumPy-like API**: Familiar interface for array operations
- **Automatic Differentiation**: Built-in gradient computation for deep learning
- **Device Support**: Native (CPU) and CUDA (GPU) backends

## Core Components

### ndarray: The Central Data Structure

The `ndarray` class is the central data structure in ChainerX, similar to NumPy's ndarray but with additional features:

- Device awareness: Arrays know which device they reside on
- Gradient tracking: Support for automatic differentiation
- Define-by-run: Dynamic computation graph construction

```python
# Example of creating and manipulating ChainerX arrays
import chainerx as chx

# Create an array on the default device
x = chx.array([[1, 2], [3, 4]], chx.float32)

# Transfer to GPU if available
if chx.get_device('cuda:0').backend.name == 'cuda':
    x = x.to_device('cuda:0')

# Enable gradient tracking
y = x.require_grad()

# Perform operations
z = chx.sum(y * y)

# Compute gradients
z.backward()

# Access gradient
grad = y.grad
```

Sources:
- [chainerx/\_docs/array.py](chainerx/_docs/array.py)
- [chainerx_cc/chainerx/array.h](chainerx_cc/chainerx/array.h)
- [chainerx_cc/chainerx/array.cc](chainerx_cc/chainerx/array.cc)

### Device System

ChainerX provides a device abstraction system that allows operations to be performed on different hardware transparently:

```mermaid
graph LR
    subgraph "Device System"
        A["Context"] --> B["Backends"]
        B --> C["Devices"]
        C --> D["Arrays"]
        
        B1["Native Backend"] --> |"CPU"| C1["native:0"]
        B2["CUDA Backend"] --> |"GPU"| C2["cuda:0, cuda:1, ..."]
        
        C1 --> D1["Arrays on CPU"]
        C2 --> D2["Arrays on GPU"]
        
        E["Device API"] --> F["device.synchronize()"]
        E --> G["array.to_device()"]
        E --> H["get_default_device()"]
        E --> I["set_default_device()"]
    end
```

Sources:
- [chainerx/\_\_init\_\_.pyi:147-189](chainerx/__init__.pyi:147-189)
- [chainerx_cc/chainerx/array.cc:399-438](chainerx_cc/chainerx/array.cc:399-438)

### Array Operations

ChainerX provides a comprehensive set of array operations categorized by functionality:

| Category | Description | Examples |
|----------|-------------|----------|
| Creation | Functions to create arrays | `empty`, `zeros`, `ones`, `arange` |
| Manipulation | Reshape and reorganize arrays | `reshape`, `transpose`, `concatenate` |
| Mathematical | Basic math operations | `add`, `subtract`, `multiply`, `divide` |
| Trigonometric | Trig functions | `sin`, `cos`, `tan` |
| Logic | Comparison and boolean operations | `equal`, `greater`, `less`, `logical_and` |
| Statistics | Statistical functions | `mean`, `sum`, `max`, `min` |
| Linear Algebra | Matrix operations | `dot`, `solve`, `svd` |
| Neural Network | NN-specific operations | `conv`, `linear`, `batch_norm` |
| Loss Functions | Training loss calculations | `softmax_cross_entropy`, `huber_loss` |

Sources:
- [docs/source/chainerx/reference/routines.rst](docs/source/chainerx/reference/routines.rst)
- [chainerx/\_docs/routines.py](chainerx/_docs/routines.py)
- [chainerx_cc/chainerx/python/routines.cc](chainerx_cc/chainerx/python/routines.cc)

## Automatic Differentiation

ChainerX includes built-in automatic differentiation capabilities to support neural network training:

```mermaid
graph TB
    subgraph "Differentiation System"
        A["Forward Computation"] --> B["Record Operations"]
        B --> C["Build Computational Graph"]
        C --> D["Backward Method/Function"]
        D --> E["Compute Gradients"]
        E --> F["Update Array Gradients"]
        
        G["array.require_grad()"] --> A
        D --> H["array.backward()"]
        D --> I["chainerx.backward()"]
        F --> J["array.grad"]
    end
```

Key features of the differentiation system:

- **Define-by-run**: Computational graph is built dynamically during execution
- **Selective gradient tracking**: Use `require_grad()` to specify which arrays need gradients
- **Multiple backward paths**: Support for multiple separate backward computations
- **Double-backward**: Support for higher-order derivatives

Sources:
- [chainerx/\_\_init\_\_.pyi:73-97](chainerx/__init__.pyi:73-97)
- [chainerx_cc/chainerx/array.h:246-290](chainerx_cc/chainerx/array.h:246-290)
- [chainerx/\_docs/array.py:301-328](chainerx/_docs/array.py:301-328)

## Loss Functions

ChainerX provides a variety of loss functions commonly used in deep learning:

```mermaid
graph LR
    subgraph "Loss Functions"
        A["Loss Functions"] --> B["Basic Losses"]
        A --> C["Classification Losses"]
        A --> D["Regression Losses"]
        
        B --> B1["absolute_error"]
        B --> B2["squared_error"]
        
        C --> C1["softmax_cross_entropy"]
        C --> C2["sigmoid_cross_entropy"]
        C --> C3["hinge"]
        
        D --> D1["huber_loss"]
        D --> D2["gaussian_kl_divergence"]
    end
```

These loss functions are differentiable and can be used directly with the automatic differentiation system.

Sources:
- [chainerx_cc/chainerx/routines/loss.h](chainerx_cc/chainerx/routines/loss.h)
- [chainerx_cc/chainerx/routines/loss.cc](chainerx_cc/chainerx/routines/loss.cc)
- [tests/chainerx_tests/unit_tests/routines_tests/test_loss.py](tests/chainerx_tests/unit_tests/routines_tests/test_loss.py)

## Integration with Chainer

ChainerX is designed to integrate seamlessly with the broader Chainer framework:

```mermaid
graph TB
    subgraph "Chainer Ecosystem"
        A["Chainer Framework"]
        B["ChainerX Backend"]
        C["CuPy Backend"]
        D["NumPy Backend"]
        
        A --> B
        A --> C
        A --> D
        
        B --> E["C++ Core"]
        B --> F["Python Bindings"]
        
        E --> G["Native Device"]
        E --> H["CUDA Device"]
        
        I["Chainer Function"] --> J["ChainerX Implementation"]
        I --> K["CuPy/NumPy Fallback"]
        
        J --> L["Optimized Performance"]
    end
```

When using ChainerX with Chainer:

1. ChainerX serves as the underlying array implementation
2. Variable objects in Chainer can wrap ChainerX arrays
3. Functions operate on ChainerX arrays for improved performance
4. Chainer's high-level APIs (Chain, Link, etc.) remain the same

Sources:
- [chainerx_cc/chainerx/python/array.cc:139-219](chainerx_cc/chainerx/python/array.cc:139-219)

## Python Interface

ChainerX provides a Python interface that closely resembles NumPy, making it familiar to users:

```python
# Example of common ChainerX operations
import chainerx as chx

# Array creation
a = chx.ones((3, 3), dtype=chx.float32)
b = chx.arange(9).reshape(3, 3)

# Mathematical operations
c = chx.dot(a, b)
d = chx.maximum(a, b)

# Neural network operations
x = chx.random.normal(size=(100, 784))
W = chx.random.normal(size=(784, 10))
y = chx.linear(x, W)
```

The Python layer is thin and directly maps to the C++ implementation for performance.

Sources:
- [chainerx/\_docs/routines.py](chainerx/_docs/routines.py)
- [chainerx_cc/chainerx/python/routines.cc](chainerx_cc/chainerx/python/routines.cc)

## Performance Considerations

ChainerX is designed for performance:

- **C++ Implementation**: Core operations implemented in C++ for speed
- **Memory Management**: Efficient memory usage and transfer between devices
- **Hardware Optimization**: Optimized kernels for different hardware
- **Minimal Overhead**: Direct mapping from Python to C++ with minimal overhead

When to use ChainerX:
- For production deep learning applications
- When performance is critical
- When utilizing multiple GPUs or different hardware

Sources:
- [chainerx_cc/chainerx/array.cc](chainerx_cc/chainerx/array.cc)
- [chainerx_cc/chainerx/python/array.cc](chainerx_cc/chainerx/python/array.cc)

## Conclusion

ChainerX provides a high-performance, hardware-agnostic array library with automatic differentiation capabilities. It serves as the accelerated backend for Chainer, enabling efficient deep learning computations while maintaining the define-by-run approach. With its comprehensive set of operations and device abstraction system, ChainerX allows seamless execution across different hardware platforms.

---

