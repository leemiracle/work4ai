<!-- source: DeepWiki mcp.deepwiki.com · repo yunjey/pytorch-tutorial · page 2 PyTorch Basics · fetched 2026-11-19 -->

# PyTorch Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/01-basics/pytorch_basics/main.py](tutorials/01-basics/pytorch_basics/main.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of fundamental PyTorch concepts and operations essential for building deep learning models. It covers tensor operations, automatic differentiation (autograd), data loading techniques, model creation, and the basic PyTorch workflow. This page serves as the foundation for understanding more complex models covered in later tutorials. For specific model implementations, see [Logistic Regression](#2.3).

## Core PyTorch Concepts

PyTorch is built around several key components that work together to enable efficient deep learning development:

```mermaid
flowchart TD
    A["Tensors"] --> B["Autograd"]
    B --> C["Neural Network Modules"]
    A --> D["Data Loading Utilities"]
    C --> E["Optimizers"]
    D --> F["Dataset Classes"]
    
    A --> G["Model Building"]
    B --> G
    C --> G
    E --> G
    F --> G
    
    G --> H["Model Training"]
    H --> I["Model Saving/Loading"]
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:25-39](), [tutorials/01-basics/pytorch_basics/main.py:46-83]()

## Tensor Operations and Autograd

### Tensors

Tensors are the fundamental data structure in PyTorch, similar to NumPy arrays but with additional capabilities for GPU acceleration and automatic differentiation. 

```mermaid
flowchart LR
    A["Tensor Creation"] --> B["Computation"]
    B --> C["Backpropagation"]
    C --> D["Gradient Access"]
    
    subgraph "Tensor Creation Methods"
        A1["torch.tensor()"]
        A2["torch.randn()"]
        A3["torch.from_numpy()"]
    end
    
    subgraph "Gradient Properties"
        D1["tensor.grad"]
        D2["requires_grad=True"]
    end
    
    A1 --> A
    A2 --> A
    A3 --> A
    D --> D1
    A --> D2
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:25-28](), [tutorials/01-basics/pytorch_basics/main.py:47-48](), [tutorials/01-basics/pytorch_basics/main.py:90-97]()

### Autograd Example

PyTorch's autograd system automatically computes gradients for all tensors with `requires_grad=True`. The following example demonstrates a simple computation and gradient calculation:

1. Create tensors with `requires_grad=True`
2. Build a computational graph
3. Perform forward computation
4. Call `.backward()` to compute gradients
5. Access gradients via `.grad` attribute

In the basic example, we can see how gradients are calculated for a simple linear function:

```mermaid
flowchart LR
    x["x = 1.0"] --> mul["*"]
    w["w = 2.0"] --> mul
    mul --> add["+"]
    b["b = 3.0"] --> add
    add --> y["y = 5.0"]
    
    subgraph "Backward Pass (Gradients)"
        dx["x.grad = 2.0"]
        dw["w.grad = 1.0"]
        db["b.grad = 1.0"]
    end
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:25-39]()

### Neural Network and Optimization

PyTorch provides high-level modules for building neural networks through the `torch.nn` package and optimizers through `torch.optim`:

```mermaid
flowchart TD
    A["Input Tensors"] --> B["Neural Network Layer\n(nn.Linear)"]
    B --> C["Predictions"]
    C --> D["Loss Function\n(nn.MSELoss)"]
    D --> E["Backward Pass\n(loss.backward())"]
    E --> F["Optimizer Step\n(optimizer.step())"]
    F --> G["Zero Gradients\n(optimizer.zero_grad())"]
    G -->|Next iteration| B
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:46-83]()

## Data Handling in PyTorch

### Converting Between NumPy and PyTorch

PyTorch provides seamless interoperability with NumPy:

| Operation | Code Example |
|-----------|--------------|
| NumPy to PyTorch | `torch.from_numpy(numpy_array)` |
| PyTorch to NumPy | `tensor.numpy()` |

Sources: [tutorials/01-basics/pytorch_basics/main.py:90-97]()

### Data Loading Pipeline

PyTorch offers efficient data loading utilities through the `torch.utils.data` module:

```mermaid
flowchart LR
    A["Dataset Class"] --> B["DataLoader"]
    B --> C["Iterator"]
    C --> D["Mini-batches"]
    
    subgraph "Dataset Types"
        A1["Built-in Datasets\ntorchvision.datasets"]
        A2["Custom Datasets\ntorch.utils.data.Dataset"]
    end
    
    A1 --> A
    A2 --> A
```

The typical data loading process involves:

1. Creating or loading a dataset (built-in or custom)
2. Configuring a DataLoader with batch size and shuffling options
3. Iterating through the DataLoader to get mini-batches

Sources: [tutorials/01-basics/pytorch_basics/main.py:104-129](), [tutorials/01-basics/pytorch_basics/main.py:136-156]()

### Custom Dataset Implementation

For custom datasets, you need to implement a class that inherits from `torch.utils.data.Dataset` with three key methods:

```mermaid
classDiagram
    class Dataset {
        <<interface>>
        __init__()
        __getitem__(index)
        __len__()
    }
    
    class CustomDataset {
        __init__() : Initialize file paths
        __getitem__(index) : Load and process one item
        __len__() : Return dataset size
    }
    
    Dataset <|-- CustomDataset
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:136-156]()

## Working with Models

### Using Pretrained Models

PyTorch provides access to pretrained models through libraries like `torchvision`:

```mermaid
flowchart TD
    A["Import Pretrained Model\ntorchvision.models"] --> B["Freeze Parameters\nparam.requires_grad = False"]
    B --> C["Replace Classification Layer\nmodel.fc = nn.Linear(...)"]
    C --> D["Forward Pass\noutputs = model(images)"]
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:163-176]()

### Saving and Loading Models

PyTorch offers two main approaches to save and load models:

| Approach | Save | Load | Notes |
|----------|------|------|-------|
| Entire Model | `torch.save(model, 'model.ckpt')` | `model = torch.load('model.ckpt')` | Saves the entire model structure with parameters |
| Parameters Only | `torch.save(model.state_dict(), 'params.ckpt')` | `model.load_state_dict(torch.load('params.ckpt'))` | Recommended approach, more flexible |

Sources: [tutorials/01-basics/pytorch_basics/main.py:183-189]()

## PyTorch Workflow

The complete PyTorch workflow combines all the concepts above into a typical deep learning pipeline:

```mermaid
flowchart TD
    A["Data Preparation\nDataset & DataLoader"] --> B["Model Definition\nnn.Module or Pretrained"]
    B --> C["Loss Function & Optimizer\nnn.Loss & optim.Optimizer"]
    C --> D["Training Loop"]
    D --> E["Model Evaluation"]
    E --> F["Model Saving\ntorch.save()"]
    
    subgraph "Training Loop"
        D1["Forward Pass"]
        D2["Loss Calculation"]
        D3["Backward Pass\nloss.backward()"]
        D4["Optimizer Step\noptimizer.step()"]
        D5["Zero Gradients\noptimizer.zero_grad()"]
    end
    
    D1 --> D2 --> D3 --> D4 --> D5
    D5 -->|Next batch| D1
```

The training workflow includes:

1. Prepare data with appropriate datasets and data loaders
2. Define model architecture (custom or pretrained)
3. Configure loss function and optimizer
4. Implement training loop with forward pass, loss calculation, backward pass, and parameter updates
5. Evaluate model performance
6. Save model for later use

Sources: [tutorials/01-basics/pytorch_basics/main.py:46-83](), [tutorials/01-basics/pytorch_basics/main.py:104-129](), [tutorials/01-basics/pytorch_basics/main.py:163-189]()

## Table of Contents in the Tutorial Code

The PyTorch Basics tutorial code is organized into seven sections as indicated in the source file:

| Section | Content | Line Numbers |
|---------|---------|--------------|
| 1 | Basic autograd example 1 | 25-39 |
| 2 | Basic autograd example 2 | 46-83 |
| 3 | Loading data from numpy | 90-97 |
| 4 | Input pipeline | 104-129 |
| 5 | Input pipeline for custom dataset | 136-156 |
| 6 | Pretrained model | 163-176 |
| 7 | Save and load model | 183-189 |

Sources: [tutorials/01-basics/pytorch_basics/main.py:8-18]()

This tutorial provides a comprehensive introduction to PyTorch fundamentals, which serve as building blocks for more advanced deep learning models covered in subsequent tutorials.

---

