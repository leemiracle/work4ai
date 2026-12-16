<!-- source: DeepWiki mcp.deepwiki.com · repo zergtant/pytorch-handbook · page 2 PyTorch Fundamentals · fetched 2026-11-19 -->

# PyTorch Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter1/2_autograd_tutorial.ipynb](chapter1/2_autograd_tutorial.ipynb)
- [chapter2/2.1.1.pytorch-basics-tensor.ipynb](chapter2/2.1.1.pytorch-basics-tensor.ipynb)
- [chapter2/2.1.2-pytorch-basics-autograd.ipynb](chapter2/2.1.2-pytorch-basics-autograd.ipynb)
- [chapter2/readme.md](chapter2/readme.md)

</details>



## Purpose and Scope

This document introduces the core components and concepts of PyTorch that form the foundation for deep learning. It covers the essential building blocks you need to understand before building neural networks with PyTorch: tensors, automatic differentiation (autograd), neural network basics, and data handling. For more advanced topics like specific neural network architectures, see [Neural Network Architectures](#3), and for practical implementations, refer to [Practical Examples](#4).

## Core PyTorch Components

The following diagram illustrates the primary components of the PyTorch framework and how they relate to each other:

```mermaid
graph TD
    A["PyTorch"] --> B["torch.Tensor"]
    A --> C["torch.autograd"]
    A --> D["torch.nn"]
    A --> E["torch.optim"]
    A --> F["torch.utils.data"]
    
    B --> B1["Basic Operations"]
    B --> B2["Device Management"]
    B --> B3["Type Conversion"]
    
    C --> C1["Automatic Differentiation"]
    C --> C2["Backward Computation"]
    C --> C3["Gradient Access"]
    
    D --> D1["Neural Network Layers"]
    D --> D2["Activation Functions"]
    D --> D3["Loss Functions"]
    
    E --> E1["Optimizers"]
    E --> E2["Learning Rate Scheduling"]
    
    F --> F1["Datasets"]
    F --> F2["Data Loading"]
    F --> F3["Transformations"]
```

Sources: [chapter2/readme.md:1-22]()

## Tensors - The Fundamental Data Structure

Tensors are the core data structure in PyTorch. Similar to NumPy's ndarray, tensors represent multi-dimensional arrays that can be processed on both CPU and GPU.

### Tensor Basics

A tensor is a multi-dimensional matrix containing elements of a single data type. The rank (number of dimensions) of a tensor can range from 0 (scalar) to n (n-dimensional array).

```mermaid
graph LR
    A["Tensor Hierarchy"] --> B["Scalar (Rank 0)"]
    A --> C["Vector (Rank 1)"]
    A --> D["Matrix (Rank 2)"]
    A --> E["N-dimensional (Rank n)"]
    
    B --> B1["tensor(3.14)"]
    C --> C1["tensor([1, 2, 3])"]
    D --> D1["tensor([[1, 2], [3, 4]])"]
    E --> E1["tensor([[[...]]]) "]
```

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:36-53](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:167-172]()

Creating a tensor can be done in several ways:

```python
# Creating a tensor from scratch
x = torch.rand(2, 3)               # Random values in [0,1]
y = torch.ones(2, 2)               # All ones
z = torch.zeros(2, 2)              # All zeros
i = torch.eye(2, 2)                # Identity matrix
s = torch.tensor(3.1415)           # Scalar from value
```

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:63-67](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:680-747]()

### Tensor Properties and Operations

Tensors have several key properties and methods:

| Property/Method | Description | Example |
|-----------------|-------------|---------|
| `.shape` or `.size()` | Returns tensor dimensions | `x.shape` or `x.size()` |
| `.dtype` | Returns tensor data type | `x.dtype` |
| `.device` | Returns the device where tensor is stored | `x.device` |
| `.item()` | Retrieves a scalar value from a single-element tensor | `scalar.item()` |
| `.to(device)` | Moves tensor to specified device (CPU/GPU) | `x.to('cuda')` |

Common tensor operations:

```python
# Basic operations
z = x + y                          # Addition
z = torch.sum(x, dim=1)            # Sum along dimension
max_val, max_idx = torch.max(x, dim=1)  # Maximum value and its index
```

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:72-95](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:773-814]()

### Data Types

PyTorch tensors support multiple data types:

| Data Type | PyTorch Method | Description |
|-----------|---------------|-------------|
| 32-bit float | `.float()` | Default tensor type |
| 64-bit float | `.double()` | Double precision |
| 32-bit integer | `.int()` | Integer type |
| 64-bit integer | `.long()` | Long integer |
| 16-bit integer | `.short()` | Short integer |
| 8-bit integer | `.char()` | Character/byte |
| 16-bit float | `.half()` | Half precision |

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:293-304](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:321-451]()

### Device Management (CPU/GPU)

One of PyTorch's key features is seamless CPU/GPU switching:

```python
# Check if CUDA is available
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Move tensors between devices
x_cpu = torch.rand(3, 3)           # Tensor on CPU
x_gpu = x_cpu.to(device)           # Move to GPU (if available)
x_cpu_again = x_gpu.cpu()          # Move back to CPU
```

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:527-643]()

### NumPy Interoperability

PyTorch provides seamless integration with NumPy:

```python
# Convert between PyTorch tensors and NumPy arrays
numpy_array = tensor.numpy()       # Tensor to NumPy
tensor = torch.from_numpy(numpy_array)  # NumPy to tensor
```

Important note: Tensor and NumPy array share the same memory location (when on CPU). Changes to one will be reflected in the other.

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:457-521]()

## Autograd - Automatic Differentiation

PyTorch's autograd system provides automatic differentiation for all operations on tensors. This enables the computation of gradients needed for optimizing neural network parameters.

```mermaid
flowchart TD
    A["Tensor Creation<br>requires_grad=True"] --> B["Forward Operations<br>z = x + y"]
    B --> C["Computation Graph<br>z.grad_fn"]
    C --> D["Backward Pass<br>z.backward()"]
    D --> E["Gradient Access<br>x.grad, y.grad"]
    
    subgraph "Computation Elements"
        F["Leaf Nodes<br>Manual Creation"]
        G["Intermediate Nodes<br>From Operations"]
        H["grad_fn<br>Records Operations"]
        I["AccumulateGrad<br>Terminal Nodes"]
    end
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:34-52](), [chapter1/2_autograd_tutorial.ipynb:19-56]()

### Gradient Tracking

To enable automatic gradient computation, set `requires_grad=True` when creating a tensor or use `.requires_grad_()` on an existing tensor:

```python
x = torch.ones(2, 2, requires_grad=True)
y = torch.rand(2, 2)
y.requires_grad_(True)  # Enable gradient tracking on existing tensor
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:64-93](), [chapter1/2_autograd_tutorial.ipynb:85-102]()

### Computing Gradients

After performing operations on tensors with gradient tracking enabled, you can compute gradients using the `.backward()` method:

```python
# Simple computation
z = x * y               # Operation creates computation graph
z.backward()            # Compute gradients
print(x.grad)           # Access gradients w.r.t. x
```

For non-scalar outputs (tensors with more than one element), you need to specify a gradient argument to `.backward()`:

```python
# For non-scalar outputs
z = x**2 + y**3
z.backward(torch.ones_like(x))  # Specify gradient argument
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:122-202](), [chapter1/2_autograd_tutorial.ipynb:223-261]()

### Disabling Gradient Tracking

You can temporarily disable gradient tracking using `torch.no_grad()` context manager:

```python
with torch.no_grad():
    # Operations here don't track gradients
    z = x + y
```

This is useful during model evaluation or when you need to perform operations that shouldn't affect gradients.

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:266-292](), [chapter1/2_autograd_tutorial.ipynb:360-385]()

### How Autograd Works Internally

PyTorch builds a directed acyclic graph (DAG) representing the computation history:

1. Each tensor has a `.grad_fn` attribute that references the function that created it
2. Leaf tensors (created by the user) have `.grad_fn = None` and `.is_leaf = True`
3. During backward pass, gradients are propagated from output to input tensors
4. Gradients accumulate in the `.grad` attribute of leaf tensors

```python
# Examining the computation graph
z = x**2 + y**3
print(z.grad_fn)        # Shows AddBackward0
print(z.grad_fn.next_functions)  # Shows PowBackward0 operations
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:304-1096]()

### Custom Autograd Functions

You can define custom autograd functions by subclassing `torch.autograd.Function` and implementing `forward` and `backward` methods:

```python
from torch.autograd import Function

class CustomFunction(Function):
    @staticmethod
    def forward(ctx, input, constant):
        ctx.constant = constant  # Save for backward
        return input * constant

    @staticmethod
    def backward(ctx, grad_output):
        return grad_output * ctx.constant, None  # Return gradients for inputs
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:1102-1154]()

## Neural Networks with nn Module

The `torch.nn` module provides the building blocks for creating neural networks.

```mermaid
flowchart TD
    A["torch.nn"] --> B["nn.Module<br>Base Class"]
    A --> C["nn.functional<br>Activation Functions"]
    A --> D["nn.Parameter<br>Trainable Parameters"]
    A --> E["Loss Functions<br>nn.MSELoss, etc."]
    
    B --> F["Layers<br>Linear, Conv2d, etc."]
    F --> G["Sequential<br>Layer Container"]
    
    subgraph "Custom Module"
        CM1["__init__(self)<br>Define layers"]
        CM2["forward(self, x)<br>Define computation"]
        CM1 --> CM2
    end
    
    B --> CM1
```

Sources: [chapter2/readme.md:5-9](), [chapter1/2_autograd_tutorial.ipynb:1-15]()

Key components of the `nn` module:

1. `nn.Module`: Base class for all neural network modules
2. Layers: `nn.Linear`, `nn.Conv2d`, `nn.LSTM`, etc.
3. Activation functions: `nn.ReLU`, `nn.Sigmoid`, etc.
4. Loss functions: `nn.MSELoss`, `nn.CrossEntropyLoss`, etc.

## Data Loading and Processing

PyTorch provides tools for efficient data loading and preprocessing through the `torch.utils.data` module.

```mermaid
flowchart LR
    A["torch.utils.data"] --> B["Dataset<br>Abstract Class"]
    A --> C["DataLoader<br>Batch Processing"]
    A --> D["transforms<br>Data Transformations"]
    
    B --> E["TensorDataset"]
    B --> F["Custom Datasets"]
    
    subgraph "DataLoader Features"
        DL1["Batching"]
        DL2["Shuffling"]
        DL3["Multiprocessing"]
        DL4["Custom Sampling"]
    end
    
    C --> DL1
    C --> DL2
    C --> DL3
    C --> DL4
```

Sources: [chapter2/readme.md:5-9]()

Key components for data handling:

1. `Dataset`: Abstract class for representing a dataset
2. `DataLoader`: Provides iteration over the dataset with batching, shuffling, and multiprocessing
3. `transforms`: Tools for data preprocessing and augmentation

## PyTorch Computation Model

The following diagram illustrates the typical PyTorch workflow for training neural networks:

```mermaid
flowchart LR
    A["Data Preparation"] --> B["Model Definition"]
    B --> C["Forward Pass"]
    C --> D["Loss Calculation"]
    D --> E["Backward Pass"]
    E --> F["Parameter Update"]
    F -->|Next Batch| C
    
    subgraph "PyTorch Components"
        P1["Tensor"]
        P2["Autograd"]
        P3["nn Module"]
        P4["Optimizer"]
    end
    
    A -.-> P1
    B -.-> P3
    C -.-> P1
    D -.-> P3
    E -.-> P2
    F -.-> P4
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:1-33](), [chapter1/2_autograd_tutorial.ipynb:1-18]()

## Key Concepts Summary

| Concept | Description | Key Components |
|---------|-------------|----------------|
| Tensor | Multi-dimensional array | Creation, operations, device management |
| Autograd | Automatic differentiation | Gradient tracking, backward pass |
| nn Module | Neural network building blocks | Layers, activations, loss functions |
| Data Handling | Data loading and preprocessing | Dataset, DataLoader, transforms |
| Optimization | Parameter updates | Optimizers, learning rate scheduling |

PyTorch's design philosophy integrates these components to provide a flexible, intuitive framework for building deep learning models. The core strength lies in its imperative programming style combined with automatic differentiation, allowing for dynamic computation graphs that can change during runtime.

Sources: [chapter2/readme.md:1-22](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:6-10]()

---

