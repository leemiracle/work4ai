<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/oslo · extra page Multi-Dimensional Tensor Parallelism · fetched 2026-11-18 -->

# Multi-Dimensional Tensor Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [oslo/torch/distributed/_initializers/initializer_tensor_3d.py](oslo/torch/distributed/_initializers/initializer_tensor_3d.py)
- [oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py](oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py)
- [oslo/torch/nn/parallel/tensor_parallel/_2p5d/_wrapper.py](oslo/torch/nn/parallel/tensor_parallel/_2p5d/_wrapper.py)
- [oslo/torch/nn/parallel/tensor_parallel/_3d/_wrapper.py](oslo/torch/nn/parallel/tensor_parallel/_3d/_wrapper.py)
- [oslo/torch/nn/parallel/tensor_parallel/utils.py](oslo/torch/nn/parallel/tensor_parallel/utils.py)
- [oslo/transformers/constants.py](oslo/transformers/constants.py)
- [tests_deprecated/torch/nn/parallel/tensor_parallel/2p5d/test_wrapper_2p5d.py](tests_deprecated/torch/nn/parallel/tensor_parallel/2p5d/test_wrapper_2p5d.py)

</details>



This document covers OSLO's advanced tensor parallelism strategies: 2D, 2.5D, and 3D tensor parallelism. These multi-dimensional approaches extend beyond the basic 1D Megatron-style parallelism to provide more sophisticated parallelization patterns for large-scale distributed training.

For basic 1D tensor parallelism concepts, see [1D Tensor Parallelism](#2.1.2). For general tensor parallelism theory and algorithms, see [Tensor Parallelism Concepts](#2.1.1).

## Overview

Multi-dimensional tensor parallelism in OSLO implements three advanced algorithms that distribute model parameters and computations across multiple dimensions simultaneously:

| Strategy | Algorithm | Process Groups | Parallelization Pattern |
|----------|-----------|----------------|------------------------|
| 2D | SUMMA | `TENSOR_2D_ROW`, `TENSOR_2D_COL` | 2D grid partitioning |
| 2.5D | Enhanced SUMMA | `TENSOR_2P5D_ROW`, `TENSOR_2P5D_COL`, `TENSOR_2P5D_DEP` | 2D grid + depth layer |
| 3D | Cubic | `TENSOR_3D_INPUT`, `TENSOR_3D_OUTPUT`, `TENSOR_3D_WEIGHT` | 3D cube partitioning |

## System Architecture

The multi-dimensional tensor parallelism system follows a hierarchical architecture where each strategy implements progressively more complex partitioning schemes:

```mermaid
graph TD
    subgraph "TensorParallel Interface"
        TP[TensorParallel]
        ITP[_TensorParallel]
    end
    
    subgraph "Multi-Dimensional Strategies"
        TP2D[_TensorParallel2D]
        TP2P5D[_TensorParallel2p5D]
        TP3D[_TensorParallel3D]
    end
    
    subgraph "Parallel Context Management"
        PC[ParallelContext]
        PM2D[ParallelMode.TENSOR_2D_*]
        PM2P5D[ParallelMode.TENSOR_2P5D_*]
        PM3D[ParallelMode.TENSOR_3D_*]
    end
    
    subgraph "Specialized Modules"
        LIN2D[Linear2D]
        LIN2P5D[Linear2p5D]
        LIN3D[Linear3D]
        EMB2D[Embedding2D/VocabParallelEmbedding2D]
        EMB2P5D[Embedding2p5D/VocabParallelEmbedding2p5D]
        EMB3D[Embedding3D/VocabParallelEmbedding3D]
        LN2D[LayerNorm2D]
        LN2P5D[LayerNorm2p5D]
        LN3D[LayerNorm3D]
    end
    
    TP --> ITP
    ITP --> TP2D
    ITP --> TP2P5D
    ITP --> TP3D
    
    TP2D --> PM2D
    TP2P5D --> PM2P5D
    TP3D --> PM3D
    
    PM2D --> PC
    PM2P5D --> PC
    PM3D --> PC
    
    TP2D --> LIN2D
    TP2D --> EMB2D
    TP2D --> LN2D
    
    TP2P5D --> LIN2P5D
    TP2P5D --> EMB2P5D
    TP2P5D --> LN2P5D
    
    TP3D --> LIN3D
    TP3D --> EMB3D
    TP3D --> LN3D
```

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py:38-89](), [oslo/torch/nn/parallel/tensor_parallel/_2p5d/_wrapper.py:34-81](), [oslo/torch/nn/parallel/tensor_parallel/_3d/_wrapper.py:38-89]()

## 2D Tensor Parallelism (SUMMA Algorithm)

The 2D tensor parallelism implementation uses the SUMMA (Scalable Universal Matrix Multiplication Algorithm) to distribute matrices across a 2D process grid.

### Process Group Organization

```mermaid
graph LR
    subgraph "2D Process Grid (summa_dim=2)"
        P00["Process (0,0)"]
        P01["Process (0,1)"]
        P10["Process (1,0)"]
        P11["Process (1,1)"]
    end
    
    subgraph "Row Groups"
        RG0["TENSOR_2D_ROW Group 0: (0,0), (0,1)"]
        RG1["TENSOR_2D_ROW Group 1: (1,0), (1,1)"]
    end
    
    subgraph "Column Groups"
        CG0["TENSOR_2D_COL Group 0: (0,0), (1,0)"]
        CG1["TENSOR_2D_COL Group 1: (0,1), (1,1)"]
    end
    
    P00 --> RG0
    P01 --> RG0
    P10 --> RG1
    P11 --> RG1
    
    P00 --> CG0
    P10 --> CG0
    P01 --> CG1
    P11 --> CG1
```

### Weight Partitioning Strategy

The `_TensorParallel2D` class implements sophisticated weight partitioning logic:

```mermaid
graph TD
    subgraph "Weight Matrix Partitioning"
        WM["Original Weight Matrix"]
        WS1["Split by summa_dim on dim=1"]
        WS2["Split by fusion_degree*summa_dim on dim=0"]
        DCQ["_deconstruct_combined_qkv if fusion_degree > 1"]
        FP["Final Partitioned Weight[row_rank][col_rank]"]
    end
    
    WM --> WS1
    WS1 --> WS2
    WS2 --> DCQ
    DCQ --> FP
```

The core slicing logic handles fused operations (like combined QKV in attention layers) through the `_deconstruct_combined_qkv` method:

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py:219-304](), [oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py:149-163]()

### Input Processing and Forward Pass

During forward pass, input tensors are scattered across the column dimension using the `scatter` function:

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py:62-79]()

## 2.5D Tensor Parallelism (Enhanced SUMMA)

The 2.5D approach extends 2D parallelism by adding a depth dimension, creating a three-level hierarchy with `tesseract_dim` as the base parallelization factor.

### Process Group Architecture

```mermaid
graph TD
    subgraph "2.5D Process Organization"
        subgraph "Depth Layer 0"
            D0_ROW["TENSOR_2P5D_ROW Groups"]
            D0_COL["TENSOR_2P5D_COL Groups"]
        end
        subgraph "Depth Layer 1"
            D1_ROW["TENSOR_2P5D_ROW Groups"]
            D1_COL["TENSOR_2P5D_COL Groups"]
        end
        DEP["TENSOR_2P5D_DEP Groups connect depth layers"]
    end
    
    D0_ROW -.-> D1_ROW
    D0_COL -.-> D1_COL
    DEP --> D0_ROW
    DEP --> D1_ROW
    DEP --> D0_COL
    DEP --> D1_COL
```

### Key Implementation Differences

The `_TensorParallel2p5D` class differs from 2D in several ways:

1. **Triple process group management**: `row_rank`, `col_rank`, and `dep_rank`
2. **Enhanced QKV deconstruction**: Uses `tessearct_dim` instead of `summa_dim`
3. **Bias handling**: Only distributes bias along the row dimension for linear layers

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/_2p5d/_wrapper.py:222-314](), [oslo/torch/nn/parallel/tensor_parallel/_2p5d/_wrapper.py:141-163]()

## 3D Tensor Parallelism (Cubic Algorithm)

The 3D implementation uses a cubic partitioning scheme where tensors are distributed across three orthogonal dimensions corresponding to input, output, and weight processing.

### Cubic Process Group Structure

```mermaid
graph TD
    subgraph "3D Cubic Partitioning (cubic_dim=2)"
        subgraph "Input Dimension Groups"
            IG0["TENSOR_3D_INPUT Group 0"]
            IG1["TENSOR_3D_INPUT Group 1"]
        end
        subgraph "Output Dimension Groups"
            OG0["TENSOR_3D_OUTPUT Group 0"]
            OG1["TENSOR_3D_OUTPUT Group 1"]
        end
        subgraph "Weight Dimension Groups"
            WG0["TENSOR_3D_WEIGHT Group 0"]
            WG1["TENSOR_3D_WEIGHT Group 1"]
        end
    end
    
    subgraph "Process Distribution"
        P000["Process (0,0,0)"]
        P001["Process (0,0,1)"]
        P010["Process (0,1,0)"]
        P011["Process (0,1,1)"]
        P100["Process (1,0,0)"]
        P101["Process (1,0,1)"]
        P110["Process (1,1,0)"]
        P111["Process (1,1,1)"]
    end
```

### Advanced Weight Slicing

The 3D approach implements the most complex weight partitioning logic:

```mermaid
graph TD
    subgraph "3D Weight Partitioning Flow"
        WM3D["Original Weight Matrix"]
        S1["Split by cubic_dim on dim=1"]
        S2["Split by fusion_degree*cubic_dim on dim=0"]
        DCQ3D["_deconstruct_combined_qkv for 3D"]
        S3["Further split by cubic_dim on dim=0"]
        FW3D["weight_list[output_rank][input_rank][weight_rank]"]
    end
    
    WM3D --> S1
    S1 --> S2
    S2 --> DCQ3D
    DCQ3D --> S3
    S3 --> FW3D
```

### Process Group Initialization

The 3D tensor parallelism requires sophisticated process group initialization handled by specialized initializers:

**Sources:** [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:160-194](), [oslo/torch/nn/parallel/tensor_parallel/_3d/_wrapper.py:240-329]()

## Communication Operations

Each multi-dimensional strategy implements specialized communication operations for gathering distributed tensors:

| Strategy | Gather Operations | Key Methods |
|----------|------------------|-------------|
| 2D | `gather_2d`, `gather_1d_twice` | Column-first gathering |
| 2.5D | `gather_2d`, `gather_1d` | Tesseract-aware gathering |
| 3D | `gather_3d`, `gather_2d`, `gather_1d` | Multi-stage 3D reconstruction |

### Gather Operation Flow

```mermaid
graph LR
    subgraph "2D Gather"
        G2D_IN["Partitioned Tensor"]
        G2D_ROW["gather along TENSOR_2D_ROW"]
        G2D_COL["gather along TENSOR_2D_COL"]
        G2D_OUT["Reconstructed Tensor"]
        G2D_IN --> G2D_ROW --> G2D_COL --> G2D_OUT
    end
    
    subgraph "3D Gather"
        G3D_IN["Partitioned Tensor"]
        G3D_W["gather along TENSOR_3D_WEIGHT"]
        G3D_2D["gather_2d with cubic_dim"]
        G3D_OUT["Reconstructed Tensor"]
        G3D_IN --> G3D_W --> G3D_2D --> G3D_OUT
    end
```

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/_2d/_ops.py](), [oslo/torch/nn/parallel/tensor_parallel/_2p5d/_ops.py](), [oslo/torch/nn/parallel/tensor_parallel/_3d/_ops.py]()

## Module Transformation Pipeline

All multi-dimensional strategies follow a consistent module transformation pipeline:

```mermaid
graph TD
    subgraph "Parallelization Pipeline"
        UMP["_update_mp_arguments"]
        PE["_parallelize_embedding"]
        PL["_parallelize_linear"]
        PLN["_parallelize_layernorm"]
        PH["_parallelize_head"]
    end
    
    subgraph "Deparallelization Pipeline"
        DE["_deparallelize_embedding"]
        DL["_deparallelize_linear"]
        DLN["_deparallelize_layernorm"]
        DH["_deparallelize_head"]
        RMP["_rollback_mp_arguments"]
    end
    
    UMP --> PE --> PL --> PLN --> PH
    DE --> DL --> DLN --> DH --> RMP
```

### Dimension Requirements

Each strategy enforces specific dimension requirements:

- **2D**: `dimension % summa_dim == 0` where `summa_dim = sqrt(tensor_parallel_size)`
- **2.5D**: `dimension % tesseract_dim == 0` where `tesseract_dim` is user-configured  
- **3D**: `dimension % cubic_dim == 0` where `cubic_dim = cbrt(tensor_parallel_size)`

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py:90-102](), [oslo/torch/nn/parallel/tensor_parallel/_2p5d/_wrapper.py:82-94](), [oslo/torch/nn/parallel/tensor_parallel/_3d/_wrapper.py:91-103]()

## Batch Input Processing

Multi-dimensional strategies handle input batching through dimension-specific scattering:

```mermaid
graph LR
    subgraph "Input Processing by Strategy"
        subgraph "2D Processing"
            I2D["Input Batch"]
            S2D["scatter on TENSOR_2D_COL"]
            O2D["Distributed Input"]
            I2D --> S2D --> O2D
        end
        
        subgraph "3D Processing"
            I3D["Input Batch"]
            S3D_W["scatter on TENSOR_3D_WEIGHT"]
            S3D_I["scatter on TENSOR_3D_INPUT"]
            O3D["Distributed Input"]
            I3D --> S3D_W --> S3D_I --> O3D
        end
    end
```

The `BATCH_DIMENSIONS_TP` constant defines which input tensor dimensions should be scattered during forward pass.

**Sources:** [oslo/transformers/constants.py:1-13](), [oslo/torch/nn/parallel/tensor_parallel/_2d/_wrapper.py:64-78](), [oslo/torch/nn/parallel/tensor_parallel/_3d/_wrapper.py:64-80]()

---

