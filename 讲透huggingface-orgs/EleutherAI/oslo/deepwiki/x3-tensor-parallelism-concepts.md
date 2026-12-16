<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/oslo · extra page Tensor Parallelism Concepts · fetched 2026-11-18 -->

# Tensor Parallelism Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/CONCEPTS/tensor_model_parallelism.md](docs/source/CONCEPTS/tensor_model_parallelism.md)
- [docs/source/CONCEPTS/tp/1d_image/98C5FDF3-0DB1-4A2F-8E99-F0EFFB453B0B.jpeg](docs/source/CONCEPTS/tp/1d_image/98C5FDF3-0DB1-4A2F-8E99-F0EFFB453B0B.jpeg)
- [docs/source/CONCEPTS/tp/1d_parallel_algorithm.md](docs/source/CONCEPTS/tp/1d_parallel_algorithm.md)
- [docs/source/CONCEPTS/tp/2d_image/2d.png](docs/source/CONCEPTS/tp/2d_image/2d.png)
- [docs/source/CONCEPTS/tp/2d_parallel_algorithm.md](docs/source/CONCEPTS/tp/2d_parallel_algorithm.md)
- [docs/source/CONCEPTS/tp/2p5d_image/2p5d.png](docs/source/CONCEPTS/tp/2p5d_image/2p5d.png)
- [docs/source/CONCEPTS/tp/2p5d_parallel_algorithm.md](docs/source/CONCEPTS/tp/2p5d_parallel_algorithm.md)
- [docs/source/CONCEPTS/tp/3d_image/E4D02BEB-A5BB-461D-9B62-213A61DB5B74.jpeg](docs/source/CONCEPTS/tp/3d_image/E4D02BEB-A5BB-461D-9B62-213A61DB5B74.jpeg)
- [docs/source/CONCEPTS/tp/3d_parallel_algorithm.md](docs/source/CONCEPTS/tp/3d_parallel_algorithm.md)
- [docs/source/TUTORIALS/image/260461C3-EA3B-405C-9B34-05BA3C781161.png](docs/source/TUTORIALS/image/260461C3-EA3B-405C-9B34-05BA3C781161.png)
- [docs/source/TUTORIALS/tensor_model_parallelism.md](docs/source/TUTORIALS/tensor_model_parallelism.md)
- [oslo/torch/nn/modules/embedding.py](oslo/torch/nn/modules/embedding.py)
- [oslo/torch/nn/modules/layer_norm.py](oslo/torch/nn/modules/layer_norm.py)
- [oslo/torch/nn/modules/linear.py](oslo/torch/nn/modules/linear.py)
- [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py](oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py)
- [oslo/transformers/mapping_utils.py](oslo/transformers/mapping_utils.py)

</details>



This document explains the theoretical foundations and algorithmic approaches behind OSLO's tensor parallelism system. It covers the four parallelization strategies (1D, 2D, 2.5D, and 3D) and their core concepts. For implementation details and usage examples, see [1D Tensor Parallelism](#2.1.2) and [Multi-Dimensional Tensor Parallelism](#2.1.3).

## Overview

Tensor parallelism is a model parallelization technique that partitions neural network parameters (weights and biases) across multiple devices to enable training of models that exceed single-device memory capacity. Unlike data parallelism which replicates the entire model, tensor parallelism splits individual tensors across devices, allowing each device to handle only a portion of the computation.

OSLO implements four distinct tensor parallelism algorithms, each with different trade-offs between memory efficiency, communication overhead, and computational complexity.

## Core Architecture

The tensor parallelism system in OSLO is built around a hierarchical architecture that abstracts different parallelization strategies behind a unified interface.

```mermaid
graph TB
    subgraph "Public API"
        TP["TensorParallel()"]
        READY["oslo.ready()"]
    end
    
    subgraph "Core Engine"
        _TP["_TensorParallel"]
        MAPPING["_TensorParallelMapping"]
    end
    
    subgraph "Algorithm Implementations"
        TP1D["_TensorParallel1D"]
        TP2D["_TensorParallel2D"] 
        TP25D["_TensorParallel2p5D"]
        TP3D["_TensorParallel3D"]
    end
    
    subgraph "Specialized Modules"
        LINEAR["Linear Modules<br/>ColLinear1D, RowLinear1D<br/>Linear2D, Linear2p5D, Linear3D"]
        EMBED["Embedding Modules<br/>Embedding1D, VocabParallelEmbedding1D<br/>Embedding2D, Embedding2p5D, Embedding3D"]
        NORM["LayerNorm Modules<br/>LayerNorm1D, LayerNorm2D<br/>LayerNorm2p5D, LayerNorm3D"]
    end
    
    TP --> _TP
    READY --> _TP
    _TP --> MAPPING
    _TP --> TP1D
    _TP --> TP2D
    _TP --> TP25D
    _TP --> TP3D
    
    TP1D --> LINEAR
    TP2D --> LINEAR
    TP25D --> LINEAR
    TP3D --> LINEAR
    
    TP1D --> EMBED
    TP2D --> EMBED
    TP25D --> EMBED
    TP3D --> EMBED
    
    TP1D --> NORM
    TP2D --> NORM
    TP25D --> NORM
    TP3D --> NORM
```

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:51-237](), [oslo/transformers/mapping_utils.py:85-243]()

## Parallelization Algorithms

### 1D Tensor Parallelism (Megatron-style)

1D tensor parallelism splits tensors along a single dimension, typically partitioning weight matrices either by rows or columns. This approach is conceptually simple but can lead to high memory usage for activations since they are not partitioned.

```mermaid
graph LR
    subgraph "Column Parallel"
        INPUT1["Input X"] --> COL1["Weight A1"]
        INPUT1 --> COL2["Weight A2"] 
        COL1 --> OUT1["Output Y1"]
        COL2 --> OUT2["Output Y2"]
        OUT1 --> GATHER1["All-Gather"]
        OUT2 --> GATHER1
        GATHER1 --> FINAL1["Final Output"]
    end
    
    subgraph "Row Parallel"
        INPUT2["Input X1<br/>Input X2"] --> ROW1["Weight B1"]
        INPUT2 --> ROW2["Weight B2"]
        ROW1 --> PARTIAL1["Partial Y1"]
        ROW2 --> PARTIAL2["Partial Y2"]
        PARTIAL1 --> REDUCE["All-Reduce"]
        PARTIAL2 --> REDUCE
        REDUCE --> FINAL2["Final Output"]
    end
```

**Key characteristics:**
- **Memory:** Parameters split, activations replicated
- **Communication:** All-gather for column parallel, all-reduce for row parallel
- **Complexity:** O(1) for parameter splitting

**Sources:** [oslo/torch/nn/modules/linear.py:38-161](), [docs/source/CONCEPTS/tp/1d_parallel_algorithm.md:1-30]()

### 2D Tensor Parallelism (SUMMA Algorithm)

2D tensor parallelism uses the SUMMA (Scalable Universal Matrix Multiplication Algorithm) to partition both input and weight matrices into a 2D grid. This reduces memory usage compared to 1D by also partitioning activations.

```mermaid
graph TB
    subgraph "2D SUMMA Decomposition"
        INPUT["Input Matrix X"] --> X11["X11"]
        INPUT --> X12["X12"]
        INPUT --> X21["X21"]
        INPUT --> X22["X22"]
        
        WEIGHT["Weight Matrix A"] --> A11["A11"]
        WEIGHT --> A12["A12"]
        WEIGHT --> A21["A21"]
        WEIGHT --> A22["A22"]
        
        X11 --> PROC00["Process (0,0)"]
        A11 --> PROC00
        X12 --> PROC01["Process (0,1)"]
        A12 --> PROC01
        X21 --> PROC10["Process (1,0)"]
        A21 --> PROC10
        X22 --> PROC11["Process (1,1)"]
        A22 --> PROC11
        
        PROC00 --> Y11["Y11"]
        PROC01 --> Y12["Y12"]
        PROC10 --> Y21["Y21"]
        PROC11 --> Y22["Y22"]
    end
```

**Key characteristics:**
- **Memory:** Both parameters and activations partitioned in 2D
- **Communication:** Row and column broadcasts in alternating steps
- **Complexity:** Requires square number of devices (4, 9, 16, ...)

**Sources:** [oslo/torch/nn/modules/linear.py:163-306](), [docs/source/CONCEPTS/tp/2d_parallel_algorithm.md:1-31]()

### 2.5D Tensor Parallelism (Enhanced SUMMA)

2.5D tensor parallelism extends the 2D approach by adding a third dimension (depth) to reduce communication overhead. It uses multiple 2D processor grids stacked in the depth dimension.

```mermaid
graph TB
    subgraph "2.5D Tesseract Decomposition"
        LAYER1["2D Grid Layer 1<br/>(depth=0)"]
        LAYER2["2D Grid Layer 2<br/>(depth=1)"]
        
        subgraph "Layer 1 Processes"
            P1_00["(0,0,0)"]
            P1_01["(0,1,0)"]
            P1_10["(1,0,0)"]
            P1_11["(1,1,0)"]
        end
        
        subgraph "Layer 2 Processes" 
            P2_00["(0,0,1)"]
            P2_01["(0,1,1)"]
            P2_10["(1,0,1)"]
            P2_11["(1,1,1)"]
        end
        
        LAYER1 --> P1_00
        LAYER1 --> P1_01
        LAYER1 --> P1_10
        LAYER1 --> P1_11
        
        LAYER2 --> P2_00
        LAYER2 --> P2_01
        LAYER2 --> P2_10
        LAYER2 --> P2_11
        
        P1_00 -.-> P2_00
        P1_01 -.-> P2_01
        P1_10 -.-> P2_10
        P1_11 -.-> P2_11
    end
```

**Key characteristics:**
- **Memory:** Further memory reduction through depth dimension
- **Communication:** Reduced through replication across depth
- **Complexity:** tesseract_dim × tesseract_dim × depth devices required

**Sources:** [oslo/torch/nn/modules/linear.py:308-451](), [docs/source/CONCEPTS/tp/2p5d_parallel_algorithm.md:1-32]()

### 3D Tensor Parallelism (Cubic Algorithm)

3D tensor parallelism partitions the computation across three dimensions (input, weight, output), creating a cubic processor arrangement for maximum parallelization.

```mermaid
graph TB
    subgraph "3D Cubic Decomposition"
        INPUT_DIM["Input Dimension"]
        WEIGHT_DIM["Weight Dimension"] 
        OUTPUT_DIM["Output Dimension"]
        
        CUBE["3D Processor Cube<br/>cubic_dim³ processes"]
        
        INPUT_DIM --> CUBE
        WEIGHT_DIM --> CUBE
        OUTPUT_DIM --> CUBE
        
        subgraph "Process Coordinates"
            P000["(i=0,w=0,o=0)"]
            P001["(i=0,w=0,o=1)"]
            P010["(i=0,w=1,o=0)"]
            P100["(i=1,w=0,o=0)"]
            PIJK["(i,w,o)"]
        end
        
        CUBE --> P000
        CUBE --> P001
        CUBE --> P010
        CUBE --> P100
        CUBE --> PIJK
    end
```

**Key characteristics:**
- **Memory:** Maximum memory distribution across all dimensions
- **Communication:** Complex 3D communication patterns
- **Complexity:** Requires cubic number of devices (8, 27, 64, ...)

**Sources:** [oslo/torch/nn/modules/linear.py:453-536](), [docs/source/CONCEPTS/tp/3d_parallel_algorithm.md:1-30]()

## Implementation Components

### Core Module Types

OSLO provides specialized implementations of fundamental neural network modules for each parallelization strategy:

| Module Type | 1D Variants | 2D Variants | 2.5D Variants | 3D Variants |
|-------------|-------------|-------------|---------------|-------------|
| **Linear** | `ColLinear1D`<br/>`RowLinear1D` | `Linear2D` | `Linear2p5D` | `Linear3D` |
| **Embedding** | `Embedding1D`<br/>`VocabParallelEmbedding1D` | `Embedding2D`<br/>`VocabParallelEmbedding2D` | `Embedding2p5D`<br/>`VocabParallelEmbedding2p5D` | `Embedding3D`<br/>`VocabParallelEmbedding3D` |
| **LayerNorm** | `LayerNorm1D` | `LayerNorm2D` | `LayerNorm2p5D` | `LayerNorm3D` |

**Sources:** [oslo/torch/nn/modules/linear.py:1-536](), [oslo/torch/nn/modules/embedding.py:1-507](), [oslo/torch/nn/modules/layer_norm.py:1-622]()

### Model Mapping System

The `_TensorParallelMapping` class defines how different transformer models should be parallelized by specifying which layers use which parallelization patterns:

```mermaid
graph LR
    subgraph "Mapping Categories"
        COLUMN["Column Parallel<br/>query, key, value<br/>c_attn, c_fc"]
        ROW["Row Parallel<br/>attention.dense<br/>c_proj, fc2"]
        OTHER["Other Parallel<br/>position_embeddings<br/>token_type_embeddings"]
        HEAD["Head Parallel<br/>lm_head, classifier<br/>qa_outputs"]
        UPDATE["Update Attributes<br/>num_attention_heads<br/>embed_dim"]
    end
    
    subgraph "Model Examples"
        GPT2["GPT2<br/>c_attn (combined QKV)<br/>c_fc, c_proj"]
        BERT["BERT<br/>query, key, value<br/>intermediate.dense"]
        T5["T5<br/>q, k, v<br/>DenseReluDense.wi"]
    end
    
    COLUMN --> GPT2
    ROW --> GPT2
    COLUMN --> BERT
    ROW --> BERT
    COLUMN --> T5
    ROW --> T5
```

**Sources:** [oslo/transformers/mapping_utils.py:85-243]()

## Algorithm Comparison

| Algorithm | Memory Efficiency | Communication Overhead | Device Requirements | Best Use Case |
|-----------|------------------|------------------------|-------------------|---------------|
| **1D** | Moderate (params only) | Low | Any power of 2 | Simple deployment, fewer devices |
| **2D** | High (params + activations) | Medium | Perfect squares (4, 9, 16...) | Balanced memory/communication |
| **2.5D** | Very High | Low | tesseract_dim × depth | Large models, many devices |
| **3D** | Maximum | High | Perfect cubes (8, 27, 64...) | Extremely large models |

**Communication Patterns:**
- **1D**: All-gather and all-reduce operations
- **2D**: Row and column broadcasts  
- **2.5D**: Reduced communication through depth replication
- **3D**: Complex 3D all-gather and broadcast patterns

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:33-48](), [docs/source/CONCEPTS/tensor_model_parallelism.md:1-21]()

---

