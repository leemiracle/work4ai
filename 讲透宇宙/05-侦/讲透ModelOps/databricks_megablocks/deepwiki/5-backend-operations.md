<!-- source: DeepWiki mcp.deepwiki.com · repo databricks/megablocks · page 5 Backend Operations · fetched 2026-11-28 -->

# Backend Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megablocks/backend/kernels.py](megablocks/backend/kernels.py)
- [megablocks/ops/binned_scatter.py](megablocks/ops/binned_scatter.py)
- [megablocks/ops/padded_scatter.py](megablocks/ops/padded_scatter.py)

</details>



The Backend Operations in MegaBlocks encompass the low-level, high-performance operations that enable efficient implementation of Mixture of Experts (MoE) models. This document details the core operations, their implementation, and how they support the rest of the MegaBlocks architecture. For information about higher-level components such as MoE layers, see [Mixture of Experts (MoE)](#2.1), or for the dMoE implementation, see [Dropless Mixture of Experts (dMoE)](#2.2).

## Overview

MegaBlocks implements highly optimized sparse operations that serve as the foundation for efficient MoE training. These operations primarily focus on token routing - moving token representations between a sequential layout and expert-specific layouts during the forward and backward passes.

```mermaid
flowchart TB
    subgraph "Backend Operations"
        direction TB
        GatherOps["Gather Operations"]
        ScatterOps["Scatter Operations"]
        WGradOps["Weight Gradient Operations"]
        
        GatherOps --> ScatterOps
        ScatterOps --> WGradOps
    end
    
    subgraph "Higher-Level Components"
        MoE["MoE Layers"]
        dMoE["dMoE Layers"]
        MLP["MLP Variants"]
    end
    
    MoE --> GatherOps
    MoE --> ScatterOps
    dMoE --> GatherOps
    dMoE --> ScatterOps
    MLP --> GatherOps
    MLP --> ScatterOps
```

Sources: [megablocks/backend/kernels.py:1-544]()

## Core Operations

The backend implements three main categories of operations, each with specialized variants:

1. **Gather Operations**: Collect token representations from their sequential layout and organize them by expert assignment
2. **Scatter Operations**: Distribute processed token representations from expert-specific layouts back to their original sequence positions
3. **Weight Gradient Operations**: Compute gradients for the routing weights during backpropagation

Each category has different implementations based on the specific data organization strategy:

| Operation Type | Standard | Padded | Binned |
|---------------|----------|--------|--------|
| Gather | `gather` | `padded_gather` | `binned_gather` |
| Scatter | `scatter` | `padded_scatter` | `binned_scatter` |
| Weight Gradient | `scatter_wgrad` | `padded_scatter_wgrad` | `binned_scatter_wgrad` |

Sources: [megablocks/backend/kernels.py:107-138](), [megablocks/backend/kernels.py:141-207](), [megablocks/backend/kernels.py:279-307](), [megablocks/backend/kernels.py:392-543]()

## Data Organization Strategies

MegaBlocks implements different strategies for organizing token data when routing to experts:

```mermaid
flowchart LR
    subgraph "Token Sequence"
        direction LR
        Tokens["Input Tokens"]
    end
    
    Tokens --> Router{"Router"}
    
    Router --> StandardOp["Standard Operations"]
    Router --> PaddedOp["Padded Operations"]
    Router --> BinnedOp["Binned Operations"]
    
    subgraph "Standard Format"
        direction TB
        StandardGather["gather()"]
        StandardScatter["scatter()"]
        StandardGather --> StandardScatter
    end
    
    subgraph "Padded Format"
        direction TB
        PaddedGather["padded_gather()"]
        PaddedScatter["padded_scatter()"]
        PaddedGather --> PaddedScatter
    end
    
    subgraph "Binned Format"
        direction TB
        BinnedGather["binned_gather()"]
        BinnedScatter["binned_scatter()"]
        BinnedGather --> BinnedScatter
    end
    
    StandardOp --> StandardGather
    PaddedOp --> PaddedGather
    BinnedOp --> BinnedGather
```

Sources: [megablocks/backend/kernels.py:107-138](), [megablocks/backend/kernels.py:392-418]()

### Standard Operations

The standard gather and scatter operations handle token routing without padding or binning. They're more straightforward but may be less efficient for irregular assignments.

### Padded Operations

Padded operations add padding to ensure better memory alignment and more efficient computation:

- **Purpose**: Handle irregular expert assignment distributions while maintaining computational efficiency
- **Implementation**: Uses padded bins to align memory access patterns

Sources: [megablocks/ops/padded_scatter.py:1-99](), [megablocks/backend/kernels.py:27-138]()

### Binned Operations

Binned operations organize tokens into fixed-size bins per expert:

- **Purpose**: Optimize for cases where experts handle similar numbers of tokens
- **Implementation**: Arranges tokens in a structure indexed by `[expert_idx][token_idx]`

Sources: [megablocks/ops/binned_scatter.py:1-60](), [megablocks/backend/kernels.py:310-450]()

## Kernel Implementation

The backend operations are implemented using Triton, a language and compiler for writing efficient custom GPU kernels.

```mermaid
flowchart TB
    subgraph "PyTorch Integration"
        direction LR
        PadScatterOp["PaddedScatterOp (autograd.Function)"]
        BinScatterOp["BinnedScatterOp (autograd.Function)"]
    end
    
    subgraph "Kernel Implementation"
        direction TB
        PaddedCopy["_padded_copy"]
        BinnedCopy["_binned_copy"]
        PaddedCopyWgrad["_padded_copy_wgrad"]
        BinnedCopyWgrad["_binned_copy_wgrad"]
    end
    
    subgraph "Public API"
        direction LR
        PaddedGather["padded_gather()"]
        PaddedScatter["padded_scatter()"]
        BinnedGather["binned_gather()"]
        BinnedScatter["binned_scatter()"]
    end
    
    PadScatterOp --> PaddedScatter
    PadScatterOp --> PaddedGather
    BinScatterOp --> BinnedScatter
    BinScatterOp --> BinnedGather
    
    PaddedScatter --> PaddedCopy
    PaddedGather --> PaddedCopy
    BinnedScatter --> BinnedCopy
    BinnedGather --> BinnedCopy
    
    PaddedScatter --> PaddedCopyWgrad
    BinnedScatter --> BinnedCopyWgrad
```

Sources: [megablocks/backend/kernels.py:34-106](), [megablocks/backend/kernels.py:316-388](), [megablocks/backend/kernels.py:227-303](), [megablocks/backend/kernels.py:457-543]()

### Triton Kernel Optimization

The kernels are optimized using Triton's autotuning capabilities to select the best kernel parameters:

```python
@triton.autotune(
    configs=[
        triton.Config({'BLOCK_X': 64}, num_warps=2),
        triton.Config({'BLOCK_X': 128}, num_warps=2),
        triton.Config({'BLOCK_X': 256}, num_warps=2),
        triton.Config({'BLOCK_X': 128}, num_warps=4),
        triton.Config({'BLOCK_X': 256}, num_warps=4),
    ],
    key=['NUM_COLUMNS'],
)
```

This approach automatically tests different thread block sizes and warp counts to find the most efficient configuration for each specific hardware and input size.

Sources: [megablocks/backend/kernels.py:34-43](), [megablocks/backend/kernels.py:217-226](), [megablocks/backend/kernels.py:315-324](), [megablocks/backend/kernels.py:457-466]()

## PyTorch Integration

The backend operations integrate with PyTorch's autograd system for seamless gradient computation:

```mermaid
classDiagram
    class torch.autograd.Function {
        +static forward()
        +static backward()
    }
    
    class PaddedScatterOp {
        +static forward(ctx, x, indices, bin_ids, weights, bins, padded_bins, top_k)
        +static backward(ctx, grad)
    }
    
    class BinnedScatterOp {
        +static forward(ctx, x, indices, weights, bins, top_k)
        +static backward(ctx, grad)
    }
    
    torch.autograd.Function <|-- PaddedScatterOp
    torch.autograd.Function <|-- BinnedScatterOp
    
    PaddedScatterOp ..> kernels.padded_scatter
    PaddedScatterOp ..> kernels.padded_gather
    PaddedScatterOp ..> kernels.padded_scatter_wgrad
    
    BinnedScatterOp ..> kernels.binned_scatter
    BinnedScatterOp ..> kernels.binned_gather
    BinnedScatterOp ..> kernels.binned_scatter_wgrad
```

Sources: [megablocks/ops/padded_scatter.py:11-98](), [megablocks/ops/binned_scatter.py:11-59]()

### Custom Forward and Backward

Each operation implements custom forward and backward methods:

1. **Forward Pass**: Saves necessary tensors for gradient computation and calls the appropriate kernel
2. **Backward Pass**: Computes gradients with respect to the inputs and routing weights

Example from `PaddedScatterOp`:

```python
@staticmethod
@custom_fwd
def forward(ctx, x, indices, bin_ids, weights, bins, padded_bins, top_k):
    maybe_x = [x] if ctx.needs_input_grad[3] else []
    ctx.save_for_backward(indices, bin_ids, weights, bins, padded_bins, *maybe_x)
    ctx.top_k = top_k
    ctx.x_shape = x.shape
    return kernels.padded_scatter(x, indices, bin_ids, weights, bins, padded_bins, top_k)
```

Sources: [megablocks/ops/padded_scatter.py:14-45](), [megablocks/ops/binned_scatter.py:14-35]()

## Data Flow During MoE Forward Pass

```mermaid
sequenceDiagram
    participant Tokens as "Input Tokens"
    participant Router as "Router"
    participant Gather as "Gather Operation"
    participant Experts as "Expert MLPs"
    participant Scatter as "Scatter Operation"
    participant Output as "Output Tokens"
    
    Tokens->>Router: Forward pass
    Router->>Router: Calculate token-to-expert assignments
    Router->>Gather: indices, bin_ids, weights, bins
    Gather->>Experts: Expertly organized tokens
    Experts->>Experts: Process tokens
    Experts->>Scatter: Processed tokens
    Scatter->>Output: Reorganize to original sequence
```

Sources: [megablocks/backend/kernels.py:107-138](), [megablocks/backend/kernels.py:141-170]()

## Technical Details

### Gather Operation Logic

The gather operation works as follows:

1. Takes a sequence of tokens and expert assignments
2. For each token-expert assignment:
   - Identifies the source token and destination expert bin
   - Copies the token to the appropriate position in the expert storage
   - Applies routing weights if provided

### Scatter Operation Logic

The scatter operation is essentially the reverse:

1. Takes expert-processed tokens and their original assignments
2. For each token:
   - Identifies the source expert bin and destination sequence position
   - Copies the processed token back to its original position
   - Applies routing weights if provided
3. If a token was assigned to multiple experts (top_k > 1), aggregates the results

Sources: [megablocks/backend/kernels.py:171-207]()

### Weight Gradient Computation

For gradient computation with respect to routing weights:

1. Computes the element-wise product of:
   - Expert-processed token values
   - Gradients flowing back through the network
2. Sums these products to calculate how routing weight changes affect the output

Sources: [megablocks/backend/kernels.py:210-308](), [megablocks/backend/kernels.py:456-543]()

## Usage in Higher-Level Components

These backend operations serve as building blocks for higher-level components in MegaBlocks:

1. **MoE Layers**: Use gather/scatter to route tokens to appropriate experts
2. **dMoE Layers**: Leverage padded operations for improved token handling
3. **Sparse MLPs**: Utilize efficient gather/scatter for block-sparse computation

Sources: [megablocks/ops/padded_scatter.py:80-98](), [megablocks/ops/binned_scatter.py:59-60]()

## Performance Considerations

The backend operations are highly optimized for GPU execution with several key optimizations:

- **Memory Access Patterns**: Designed to minimize non-coalesced memory access
- **Thread Block Tuning**: Automatic parameter tuning for optimal GPU utilization
- **Memory Overhead**: Minimized by only saving necessary tensors for backward pass
- **Custom Kernels**: Direct implementation in Triton avoids overhead of generic PyTorch operations

Sources: [megablocks/backend/kernels.py:34-43](), [megablocks/ops/padded_scatter.py:26-34]()

These optimizations make MegaBlocks highly efficient for training large MoE models, particularly when dealing with sparse expert activations that would otherwise be inefficient with standard deep learning frameworks.

---

