<!-- source: DeepWiki mcp.deepwiki.com · repo databricks/megablocks · page 3 Layer Implementations · fetched 2026-11-28 -->

# Layer Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megablocks/layers/glu.py](megablocks/layers/glu.py)
- [megablocks/layers/mlp.py](megablocks/layers/mlp.py)

</details>



This page provides a detailed overview of the different neural network layer implementations available in MegaBlocks. These layers serve as the essential building blocks for constructing Mixture of Experts (MoE) and Dropless Mixture of Experts (dMoE) architectures. For information about MoE and dMoE architecture designs, see [Core Architecture](#2) and its sub-pages.

## Layer Types Overview

MegaBlocks provides several specialized layer implementations optimized for sparse expert computation:

1. **MLP Variants** - Multiple implementations of Multi-Layer Perceptrons
2. **GLU Variants** - Gated Linear Unit implementations 

Both categories include specialized variants for different operational contexts:
- Standard variants for regular processing
- Sparse variants for sparse tensor operations
- Grouped variants for efficient batch processing
- Shared variants for shared expert functionality
- Memory-optimized variants for reduced memory footprint

```mermaid
flowchart TD
    subgraph "MegaBlocks Layer Implementations"
        direction LR
        MLP["MLP Variants"]
        GLU["GLU Variants"]
    end

    MLP --> BaseMLP["MLP (base class)"]
    MLP --> SparseMLP["SparseMLP"]
    MLP --> GroupedMLP["GroupedMLP"]
    MLP --> SharedMLP["SharedMLP"]
    MLP --> MemOpt["Memory-Optimized Variants"]
    
    GLU --> SparseGLU["SparseGLU"]
    GLU --> GroupedGLU["GroupedGLU"]
    GLU --> SharedGLU["SharedGLU"]
    GLU --> MemOptGLU["Memory-Optimized Variants"]
    
    MemOpt --> MemOptMLP["MemoryOptimizedMLP"]
    MemOpt --> MemOptGroupedMLP["MemoryOptimizedGroupedMLP"]
    
    MemOptGLU --> MemOptGroupedGLU["MemoryOptimizedGroupedGLU"]
    
    SparseMLP --> GroupedMLP
    SparseGLU --> GroupedGLU
```

Sources: [megablocks/layers/mlp.py:91-574]()(entire file review), [megablocks/layers/glu.py:19-224]()(entire file review)

## MLP Variants

MegaBlocks provides multiple MLP (Multi-Layer Perceptron) implementations, each optimized for different use cases within MoE models.

### Class Hierarchy

```mermaid
classDiagram
    class "torch.nn.Module" {
        +forward()
    }
    class "torch.autograd.Function" {
        +forward()
        +backward()
    }
    class "MLP" {
        +w1: Parameter
        +w2: Parameter
        +forward(x)
    }
    class "SparseMLP" {
        +w1: Parameter
        +w2: Parameter
        +forward(x, topo)
    }
    class "GroupedMLP" {
        +forward(x, tokens_per_expert)
    }
    class "SharedMLP" {
        +up_proj
        +down_proj
        +forward(x)
    }
    class "MemoryOptimizedMLP" {
        +forward(ctx, x, w1, w2, topo, activation_fn)
        +backward(ctx, grad)
    }
    class "MemoryOptimizedGroupedMLP" {
        +forward(ctx, x, w1, w2, batch_sizes, activation_fn)
        +backward(ctx, grad)
    }
    
    "torch.nn.Module" <|-- "MLP"
    "torch.nn.Module" <|-- "SharedMLP"
    "MLP" <|-- "SparseMLP"
    "SparseMLP" <|-- "GroupedMLP"
    "torch.autograd.Function" <|-- "MemoryOptimizedMLP"
    "torch.autograd.Function" <|-- "MemoryOptimizedGroupedMLP"
```

Sources: [megablocks/layers/mlp.py:91-167]()(MLP class), [megablocks/layers/mlp.py:308-394]()(SparseMLP class), [megablocks/layers/mlp.py:499-523]()(GroupedMLP class), [megablocks/layers/mlp.py:526-574]()(SharedMLP class), [megablocks/layers/mlp.py:187-302]()(MemoryOptimizedMLP class), [megablocks/layers/mlp.py:397-496]()(MemoryOptimizedGroupedMLP class)

### MLP (Base Class)

The base `MLP` class represents a standard Multi-Layer Perceptron for MoE models:

- **Purpose**: Provides the fundamental feed-forward network functionality for experts
- **Key Features**:
  - Support for expert model parallelism
  - Built-in gradient scaling for distributed training
  - Weight initialization suitable for expert modules

**Implementation Details**:
- Two weight matrices `w1` and `w2` shaped for expert computation
- Forward pass performs two matrix multiplications with an activation function in between
- Uses expert parallel attributes for distributed training

Sources: [megablocks/layers/mlp.py:91-167]()

### SparseMLP

`SparseMLP` extends the base MLP to efficiently handle sparse computation patterns:

- **Purpose**: Optimizes computation when only a subset of tokens are routed to each expert
- **Key Features**:
  - Uses sparse matrix operations (`stk.ops.sdd` and `stk.ops.dsd`)
  - Support for topology-aware sparse computation
  - Optional memory optimization

**Implementation Details**:
- Takes a `topo` parameter containing the sparse computation pattern
- Uses sparse matrix multiplication for efficient forward computation
- Can use `memory_optimized_mlp` for reduced memory footprint

Sources: [megablocks/layers/mlp.py:308-394]()

### GroupedMLP

`GroupedMLP` further extends `SparseMLP` to handle grouped operations:

- **Purpose**: Optimizes computation when tokens are grouped by expert assignment
- **Key Features**:
  - Uses grouped matrix multiplication for efficient batch processing
  - Takes a `tokens_per_expert` parameter instead of a topology
  - Supports memory optimization through `MemoryOptimizedGroupedMLP`

**Implementation Details**:
- Reshapes the weight matrices for grouped operations
- Uses the grouped GEMM operations from the `grouped_gemm_util` module
- Expects `tokens_per_expert` to indicate how many tokens are assigned to each expert

Sources: [megablocks/layers/mlp.py:499-523]()

### SharedMLP

`SharedMLP` is a separate implementation specifically for shared experts:

- **Purpose**: Provides a shared expert that processes all tokens
- **Key Features**:
  - Standard MLP structure with separate projection modules
  - Support for weighted sum with expert outputs
  - Compatible with LLM-Foundry initialization

**Implementation Details**:
- Uses separate `up_proj` and `down_proj` modules instead of direct weight matrices
- Supports various activation functions
- Includes a method for adding shared expert output to expert output

Sources: [megablocks/layers/mlp.py:526-574]()

### Memory-Optimized Variants

MegaBlocks provides memory-optimized implementations of both SparseMLP and GroupedMLP:

- **MemoryOptimizedMLP**: A custom autograd function for SparseMLP
- **MemoryOptimizedGroupedMLP**: A custom autograd function for GroupedMLP

These implementations manually schedule memory reuse to reduce peak memory consumption during training, which is crucial for large models.

**Key Memory Optimization Techniques**:
- Recomputation of intermediate values during backward pass
- In-place updates to reuse memory allocations
- Careful scheduling of operations to minimize active memory footprint

Sources: [megablocks/layers/mlp.py:187-302]()(MemoryOptimizedMLP), [megablocks/layers/mlp.py:397-496]()(MemoryOptimizedGroupedMLP)

## GLU Variants

Gated Linear Units (GLU) provide an alternative to standard MLPs with potentially better performance for certain tasks. MegaBlocks implements several GLU variants that parallel the MLP implementations.

### Class Hierarchy

```mermaid
classDiagram
    class "SparseMLP" {
        +w1: Parameter
        +w2: Parameter
        +forward(x, topo)
    }
    class "torch.autograd.Function" {
        +forward()
        +backward()
    }
    class "SharedMLP" {
        +up_proj
        +down_proj
        +forward(x)
    }
    class "SparseGLU" {
        +w1: Parameter
        +v1: Parameter
        +w2: Parameter
        +forward(x, topo)
    }
    class "GroupedGLU" {
        +forward(x, tokens_per_expert)
    }
    class "SharedGLU" {
        +gate_proj
        +up_proj
        +down_proj
        +forward(x)
    }
    class "MemoryOptimizedGroupedGLU" {
        +forward(ctx, x, w1, v1, w2, batch_sizes, activation_fn)
        +backward(ctx, grad)
    }
    
    "SparseMLP" <|-- "SparseGLU"
    "SparseGLU" <|-- "GroupedGLU"
    "SharedMLP" <|-- "SharedGLU"
    "torch.autograd.Function" <|-- "MemoryOptimizedGroupedGLU"
```

Sources: [megablocks/layers/glu.py:19-43]()(SparseGLU class), [megablocks/layers/glu.py:173-205]()(GroupedGLU class), [megablocks/layers/glu.py:208-224]()(SharedGLU class), [megablocks/layers/glu.py:66-170]()(MemoryOptimizedGroupedGLU class)

### SparseGLU

`SparseGLU` extends `SparseMLP` to implement the GLU architecture:

- **Purpose**: Provides an alternative expert architecture with gating mechanism
- **Key Features**:
  - Additional `v1` weight matrix for gating
  - Sparse operation support
  - Expert parallelism support

**Implementation Details**:
- Uses three weight matrices: `w1`, `v1`, and `w2`
- Applies activation to one path and multiplies with the other path
- Uses sparse matrix operations for efficient computation

Sources: [megablocks/layers/glu.py:19-63]()

### GroupedGLU

`GroupedGLU` extends `SparseGLU` for grouped operations:

- **Purpose**: Optimizes GLU computation when tokens are grouped by expert assignment
- **Key Features**:
  - Uses grouped matrix multiplication for efficient batch processing
  - Takes a `tokens_per_expert` parameter instead of a topology
  - Supports memory optimization through `MemoryOptimizedGroupedGLU`

**Implementation Details**:
- Reshapes the weight matrices for grouped operations
- Uses the grouped GEMM operations from the `grouped_gemm_util` module
- Multiplies activation output with gate output for GLU behavior

Sources: [megablocks/layers/glu.py:173-205]()

### SharedGLU

`SharedGLU` extends `SharedMLP` to implement the shared expert with GLU architecture:

- **Purpose**: Provides a shared expert with gating mechanism
- **Key Features**:
  - Based on the SharedMLP implementation
  - Adds a gate projection path
  - Compatible with LLM-Foundry initialization

**Implementation Details**:
- Uses separate `gate_proj`, `up_proj`, and `down_proj` modules
- Multiplies activation output with gate output
- Inherits shared expert functionality from `SharedMLP`

Sources: [megablocks/layers/glu.py:208-224]()

### Memory-Optimized Variants

MegaBlocks provides a memory-optimized implementation for GroupedGLU:

- **MemoryOptimizedGroupedGLU**: A custom autograd function for GroupedGLU

This implementation uses the same memory optimization techniques as the MLP variants, adapted for the GLU architecture.

Sources: [megablocks/layers/glu.py:66-170]()

## Common Design Patterns

The layer implementations in MegaBlocks follow several common design patterns:

### Layer Variant Relationships

```mermaid
flowchart TD
    subgraph "Common Patterns"
        direction LR
        Base["Base Implementation"]
        Sparse["Sparse Variant"]
        Grouped["Grouped Variant"]
        MemOpt["Memory-Optimized"]
        Shared["Shared Variant"]
    end
    
    Base --> Sparse
    Sparse --> Grouped
    Grouped --> MemOpt
    Base --> Shared
    
    subgraph "Apply to"
        MLP["MLP Architecture"]
        GLU["GLU Architecture"]
    end
    
    MLP --- Patterns
    GLU --- Patterns
    
    Patterns --> Common
```

Sources: [megablocks/layers/mlp.py:91-574](), [megablocks/layers/glu.py:19-224]()

### Key Design Patterns:

1. **Inheritance for Specialization**: Layer variants inherit from base classes and add specialized functionality
2. **Memory Optimization via Custom Autograd**: Memory-intensive operations are optimized through custom autograd functions
3. **Expert Parallelism Support**: All layers support expert model parallelism for distributed training
4. **Consistent Interface**: Similar interfaces across different layer types for easy interchangeability
5. **Flexible Activation Functions**: Support for various activation functions through the Arguments configuration
6. **Gradient Scaling**: Built-in support for gradient scaling in distributed settings

### Key Components Shared Across Implementations:

| Component | Purpose | Found In |
|-----------|---------|----------|
| `Arguments` | Configuration for layer behavior | All layer implementations |
| `mpu` utilities | Expert model parallelism support | All layer implementations |
| `stk.ops` | Sparse tensor operations | Sparse layer variants |
| `grouped_gemm_util` | Grouped matrix multiplication | Grouped layer variants |
| `scale_gradient` | Gradient scaling for distributed training | All expert-parallel layers |
| `activation_fn` | Activation function application | All layer implementations |

Sources: [megablocks/layers/mlp.py:13-16]()(imports), [megablocks/layers/glu.py:4-16]()(imports)

## Usage in MoE and dMoE Models

These layer implementations are used in different contexts within MegaBlocks:

1. **In Standard MoE Models**:
   - `MLP` class is used for expert computation
   - `SharedMLP` may be used as a shared expert

2. **In Dropless MoE (dMoE) Models**:
   - `SparseMLP` or `GroupedMLP` are used for efficient sparse computation
   - `MemoryOptimizedMLP` or `MemoryOptimizedGroupedMLP` may be used for memory efficiency

3. **When Using GLU Architectures**:
   - The corresponding GLU variants replace the MLP variants

For more details on how these layers are integrated into MoE and dMoE models, see [Mixture of Experts (MoE)](#2.1) and [Dropless Mixture of Experts (dMoE)](#2.2).

Sources: [megablocks/layers/mlp.py:91-167]()(MLP), [megablocks/layers/mlp.py:308-394]()(SparseMLP), [megablocks/layers/glu.py:19-63]()(SparseGLU)

---

