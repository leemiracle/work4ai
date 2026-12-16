<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/oslo · extra page 1D Tensor Parallelism · fetched 2026-11-18 -->

# 1D Tensor Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/nn/modules/embedding.py](oslo/torch/nn/modules/embedding.py)
- [oslo/torch/nn/modules/layer_norm.py](oslo/torch/nn/modules/layer_norm.py)
- [oslo/torch/nn/modules/linear.py](oslo/torch/nn/modules/linear.py)
- [oslo/torch/nn/parallel/tensor_parallel/_1d/_ops.py](oslo/torch/nn/parallel/tensor_parallel/_1d/_ops.py)
- [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py](oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py)
- [oslo/torch/nn/parallel/tensor_parallel/__init__.py](oslo/torch/nn/parallel/tensor_parallel/__init__.py)
- [oslo/torch/nn/parallel/tensor_parallel/mapping.py](oslo/torch/nn/parallel/tensor_parallel/mapping.py)
- [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py](oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py)
- [oslo/transformers/mapping_utils.py](oslo/transformers/mapping_utils.py)

</details>



This document covers OSLO's implementation of 1D tensor parallelism, a parallelization strategy that distributes model parameters across multiple processes along a single dimension. This approach, also known as Megatron-style parallelism, splits linear layers, embeddings, and layer normalization operations to enable training of large models that exceed single-device memory capacity.

For broader tensor parallelism concepts including 2D, 2.5D, and 3D approaches, see [Multi-Dimensional Tensor Parallelism](#2.1.3). For information about other parallelization strategies, see [Pipeline Parallelism](#2.2), [Data Parallelism](#2.3), and [Expert Parallelism](#2.4).

## Overview

1D tensor parallelism divides model parameters along either the input dimension (row parallelism) or output dimension (column parallelism). Each process holds a slice of the original tensor and performs local computations, with communication operations coordinating between processes to maintain mathematical equivalence to the unpartitioned model.

The strategy supports several key model components:
- **Linear layers**: Split as column-parallel or row-parallel based on usage patterns
- **Embeddings**: Split either along embedding dimension or vocabulary dimension  
- **Layer normalization**: Coordinated statistics computation across processes
- **Model heads**: Special handling for output layers with vocabulary parallelism

Sources: [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:32-54]()

## Architecture Overview

The 1D tensor parallelism system consists of several key components that work together to distribute and coordinate model computation:

```mermaid
graph TD
    subgraph "User Interface"
        TP["TensorParallel()"]
        READY["oslo.ready()"]
    end
    
    subgraph "1D Implementation"
        TP1D["_TensorParallel1D"]
        MAPPING["TensorParallelMapping"]
    end
    
    subgraph "Parallel Modules"
        COL["ColLinear1D"]
        ROW["RowLinear1D"] 
        EMB1D["Embedding1D"]
        VOCAB["VocabParallelEmbedding1D"]
        LN1D["LayerNorm1D"]
    end
    
    subgraph "Communication Operations"
        BROADCAST["broadcast_tensor_1d"]
        REDUCE["reduce_tensor_1d"]
        GATHER["gather_tensor_1d"]
        SCATTER["scatter_tensor_1d"]
    end
    
    TP --> TP1D
    READY --> TP1D
    TP1D --> MAPPING
    
    TP1D --> COL
    TP1D --> ROW
    TP1D --> EMB1D
    TP1D --> VOCAB
    TP1D --> LN1D
    
    COL --> BROADCAST
    COL --> GATHER
    ROW --> SCATTER
    ROW --> REDUCE
    EMB1D --> GATHER
    VOCAB --> REDUCE
```

Sources: [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:51-62](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:32-54]()

## Core Components

### _TensorParallel1D Wrapper

The `_TensorParallel1D` class serves as the main orchestrator for 1D tensor parallelism. It analyzes the input model using mapping information and replaces standard PyTorch modules with their parallel equivalents.

The wrapper performs several key operations during initialization:
- Maps model layers to parallelization strategies using `TensorParallelMapping`
- Resizes vocabulary and output dimensions to ensure divisibility by world size
- Coordinates the parallelization process across different module types

**Key Methods:**
- `parallelize()`: Converts standard modules to parallel versions
- `deparallelize()`: Restores original module structure for checkpointing
- `_update_mp_arguments()`: Adjusts model hyperparameters for parallelization

Sources: [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:32-54](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:64-70]()

### Linear Layer Parallelization

1D tensor parallelism implements two complementary strategies for linear layers:

**Column Parallelism (`ColLinear1D`)**:
- Splits output features across processes: each process computes `Y = XW_i` where `W_i` is a slice of the weight matrix
- Requires `gather_output=True` if the next layer needs the full tensor
- Used for layers like query/key/value projections and feed-forward input layers

**Row Parallelism (`RowLinear1D`)**:
- Splits input features across processes: each process computes partial results that are summed
- Requires all-reduce operation to combine partial results
- Used for attention output projections and feed-forward output layers

```mermaid
graph LR
    subgraph "Column Parallel Example"
        X1["Input X"] --> W1["W_slice_0"]
        X2["Input X"] --> W2["W_slice_1"] 
        W1 --> Y1["Y_0"]
        W2 --> Y2["Y_1"]
        Y1 --> GATHER1["all_gather"]
        Y2 --> GATHER1
        GATHER1 --> OUT1["Complete Output"]
    end
    
    subgraph "Row Parallel Example"  
        X3["X_slice_0"] --> W3["Weight W"]
        X4["X_slice_1"] --> W4["Weight W"]
        W3 --> Y3["Partial Y_0"]
        W4 --> Y4["Partial Y_1"]
        Y3 --> REDUCE1["all_reduce"]
        Y4 --> REDUCE1
        REDUCE1 --> OUT2["Complete Output"]
    end
```

Sources: [oslo/torch/nn/modules/linear.py:38-100](), [oslo/torch/nn/modules/linear.py:102-161]()

### Embedding Layer Parallelization

1D tensor parallelism supports two embedding parallelization strategies:

**Feature Parallelism (`Embedding1D`)**:
- Splits embedding dimension across processes
- Each process holds embeddings with reduced feature count
- All-gather operation reconstructs full embeddings when needed

**Vocabulary Parallelism (`VocabParallelEmbedding1D`)**:
- Splits vocabulary across processes using `VocabUtility` for range calculation
- Each process handles a subset of vocabulary indices
- Masks invalid indices and uses all-reduce to combine results

The vocabulary utility calculates index ranges for each process:

| Process | Vocab Range | Responsibility |
|---------|-------------|----------------|
| 0 | [0, V/N) | First N/V tokens |
| 1 | [V/N, 2V/N) | Second N/V tokens |
| ... | ... | ... |
| N-1 | [(N-1)V/N, V) | Last N/V tokens |

Sources: [oslo/torch/nn/modules/embedding.py:30-75](), [oslo/torch/nn/modules/embedding.py:77-136](), [oslo/torch/nn/modules/embedding.py:11-28]()

## Communication Operations

The 1D implementation provides autograd-compatible communication primitives that handle both forward and backward passes:

### Core Communication Functions

```mermaid
graph TD
    subgraph "Forward Operations"
        BCAST["broadcast_tensor_1d"] 
        REDUCE["reduce_tensor_1d"]
        GATHER["gather_tensor_1d"]
        SCATTER["scatter_tensor_1d"]
    end
    
    subgraph "Autograd Functions"
        BCAST_AG["_BroadcastTensor1D"]
        REDUCE_AG["_ReduceTensor1D"] 
        GATHER_AG["_GatherTensor1D"]
        SCATTER_AG["_ScatterTensor1D"]
    end
    
    subgraph "Backward Handling"
        BCAST_BACK["all_reduce gradients"]
        REDUCE_BACK["pass through gradients"]
        GATHER_BACK["scatter gradients"]
        SCATTER_BACK["all_gather gradients"]
    end
    
    BCAST --> BCAST_AG
    REDUCE --> REDUCE_AG
    GATHER --> GATHER_AG
    SCATTER --> SCATTER_AG
    
    BCAST_AG --> BCAST_BACK
    REDUCE_AG --> REDUCE_BACK
    GATHER_AG --> GATHER_BACK
    SCATTER_AG --> SCATTER_BACK
```

**Operation Details:**
- `broadcast_tensor_1d`: Passes tensor forward unchanged, all-reduces gradients backward
- `reduce_tensor_1d`: All-reduces tensor forward, passes gradients unchanged backward  
- `gather_tensor_1d`: All-gathers tensor forward, scatters gradients backward
- `scatter_tensor_1d`: Scatters tensor forward, all-gathers gradients backward

Sources: [oslo/torch/nn/parallel/tensor_parallel/_1d/_ops.py:17-52](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_ops.py:55-109](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_ops.py:138-157]()

## Model Mapping and Parallelization Strategy

The 1D implementation uses a sophisticated mapping system to determine how each model component should be parallelized. The `_TensorParallelMapping` class provides model-specific configurations:

### Mapping Configuration Example

For GPT2 models, the mapping specifies:
- **Column parallel**: `c_attn` (with combined QKV), `c_fc`, `q_attn`
- **Row parallel**: `c_proj` 
- **Other embeddings**: `wpe` (positional embeddings)
- **Heads**: `lm_head`, `score`, `classifier`, `summary`
- **Updates**: `embed_dim`, `split_size`, `num_heads`

The mapping system handles several advanced features:
- **Combined QKV**: Special handling for layers that concatenate query, key, and value projections
- **Reversed parameters**: Some models use transposed weight matrices
- **Gather output**: Controls whether to reconstruct full tensors after column parallelism

Sources: [oslo/transformers/mapping_utils.py:159-166](), [oslo/torch/nn/parallel/tensor_parallel/mapping.py:43-91]()

### Parallelization Process

The `_TensorParallel1D.parallelize()` method orchestrates the conversion process:

```mermaid
graph TD
    START["parallelize()"] --> UPDATE["_update_mp_arguments()"]
    UPDATE --> EMB["_parallelize_embedding()"]
    EMB --> LINEAR["_parallelize_linear()"]
    LINEAR --> NORM["_parallelize_layernorm()"]
    NORM --> HEAD["_parallelize_head()"]
    HEAD --> ARGS["_update_module_arguments()"]
    
    subgraph "Module Replacement"
        EMB --> EMB_TYPES["Embedding1D<br/>VocabParallelEmbedding1D"]
        LINEAR --> LINEAR_TYPES["ColLinear1D<br/>RowLinear1D"]
        NORM --> NORM_TYPES["LayerNorm1D"]
        HEAD --> HEAD_TYPES["ColLinear1D"]
    end
```

**Process Steps:**
1. **Update Arguments**: Adjust model hyperparameters (attention heads, hidden size) for world size
2. **Embedding Parallelization**: Replace embeddings based on usage (input embeddings get vocab parallelism)
3. **Linear Parallelization**: Apply column/row parallelism based on mapping rules
4. **LayerNorm Parallelization**: Convert to parallel layer normalization
5. **Head Parallelization**: Special handling for output layers with tied embeddings

Sources: [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:64-70](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:72-84]()

## Advanced Features

### Combined QKV Handling

Many transformer models concatenate query, key, and value projections into a single linear layer for efficiency. 1D tensor parallelism provides special handling for these combined operations:

- **Fusion Degree**: Calculated as the ratio between larger and smaller weight dimensions
- **Deconstruction**: Splits combined tensors while maintaining QKV grouping across processes
- **Reconstruction**: Reassembles combined tensors during deparallelization

Sources: [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:142-147](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:558-567]()

### Model Deparallelization

The system supports converting parallelized models back to standard PyTorch modules for compatibility with checkpointing and inference systems:

```mermaid
graph TD
    START["deparallelize()"] --> EMB_DEP["_deparallelize_embedding()"]
    EMB_DEP --> LINEAR_DEP["_deparallelize_linear()"]  
    LINEAR_DEP --> HEAD_DEP["_deparallelize_head()"]
    HEAD_DEP --> ROLLBACK["_rollback_mp_arguments()"]
    
    subgraph "Reconstruction Operations"
        EMB_DEP --> GATHER_EMB["all_gather embeddings"]
        LINEAR_DEP --> GATHER_LIN["all_gather weights"]
        HEAD_DEP --> GATHER_HEAD["all_gather heads"]
    end
    
    subgraph "Module Restoration"
        GATHER_EMB --> NN_EMB["nn.Embedding"]
        GATHER_LIN --> NN_LIN["nn.Linear"]
        GATHER_HEAD --> NN_HEAD["nn.Linear"]
    end
```

Sources: [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:388-394](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:440-487]()

## Usage Patterns

### Typical 1D Tensor Parallelism Flow

1. **Model Preparation**: Model vocabulary and linear layer dimensions are resized to be divisible by world size
2. **Parallelization**: Standard modules are replaced with their 1D parallel equivalents
3. **Training**: Forward and backward passes use communication operations transparently
4. **Checkpointing**: Model is deparallelized before saving, reparallelized after loading

### Memory and Communication Trade-offs

1D tensor parallelism provides several benefits and trade-offs:

**Benefits:**
- Reduces memory usage per device by splitting parameters
- Maintains identical forward/backward semantics to unpartitioned model
- Supports arbitrary world sizes (with dimension divisibility constraints)

**Communication Overhead:**
- Column parallel layers require all-gather operations (high bandwidth)
- Row parallel layers require all-reduce operations (lower bandwidth) 
- Embedding layers may require all-gather or all-reduce depending on strategy

Sources: [oslo/torch/nn/parallel/tensor_parallel/_1d/_wrapper.py:32-54](), [oslo/torch/nn/parallel/tensor_parallel/_1d/_ops.py:17-176]()

---

