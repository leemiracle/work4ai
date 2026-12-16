<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/oslo · page 2 Parallelization Strategies · fetched 2026-11-18 -->

# Parallelization Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/nn/modules/embedding.py](oslo/torch/nn/modules/embedding.py)
- [oslo/torch/nn/modules/layer_norm.py](oslo/torch/nn/modules/layer_norm.py)
- [oslo/torch/nn/modules/linear.py](oslo/torch/nn/modules/linear.py)
- [oslo/torch/nn/parallel/__init__.py](oslo/torch/nn/parallel/__init__.py)
- [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py](oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py)
- [oslo/transformers/mapping_utils.py](oslo/transformers/mapping_utils.py)

</details>



This document provides a comprehensive overview of the parallelization strategies available in OSLO for distributed deep learning. OSLO supports four main parallelization approaches that can be combined to efficiently train large-scale models across multiple devices and nodes.

For detailed implementation guides of specific strategies, see [Tensor Parallelism](#2.1), [Pipeline Parallelism](#2.2), [Data Parallelism](#2.3), and [Expert Parallelism](#2.4). For information about the training framework that orchestrates these strategies, see [Training Framework](#3).

## Parallelization Strategy Overview

OSLO provides four fundamental parallelization strategies that can be combined for optimal performance across different model architectures and hardware configurations.

```mermaid
graph TB
    subgraph "OSLO Parallelization Strategies"
        TP["TensorParallel()<br/>Model Layer Distribution"]
        PP["PipelineParallel()<br/>Sequential Layer Distribution"] 
        DP["DataParallel()<br/>Batch Distribution"]
        EP["ExpertParallel()<br/>MoE Distribution"]
    end
    
    subgraph "Core Infrastructure"
        PC["ParallelContext<br/>Process Group Management"]
        PM["ParallelMode<br/>Coordination Modes"]
    end
    
    subgraph "Specialized Modules"
        LINEAR["Linear Variants<br/>ColLinear1D, RowLinear1D, Linear2D, etc."]
        EMB["Embedding Variants<br/>Embedding1D, VocabParallelEmbedding1D, etc."]
        LN["LayerNorm Variants<br/>LayerNorm1D, LayerNorm2D, etc."]
    end
    
    TP --> PC
    PP --> PC
    DP --> PC
    EP --> PC
    
    PC --> PM
    
    TP --> LINEAR
    TP --> EMB
    TP --> LN
    
    style TP fill:#f9f9f9
    style PP fill:#f9f9f9
    style DP fill:#f9f9f9
    style EP fill:#f9f9f9
```

**Sources:** [oslo/torch/nn/parallel/__init__.py:1-4](), [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:51-62]()

## Tensor Parallelism Architecture

Tensor parallelism is OSLO's most sophisticated parallelization strategy, offering four different algorithms with increasing complexity and performance characteristics.

```mermaid
graph TD
    subgraph "Public API"
        READY["oslo.ready()<br/>Model Initialization"]
        TP_FUNC["TensorParallel(module, parallel_context)<br/>Public Function"]
    end
    
    subgraph "Internal Coordination"
        TP_INTERNAL["_TensorParallel<br/>Internal Wrapper Class"]
        MAPPING["_TensorParallelMapping<br/>Model-specific Rules"]
    end
    
    subgraph "Algorithm Implementations"
        TP1D["_TensorParallel1D<br/>Megatron-style Parallelism"]
        TP2D["_TensorParallel2D<br/>SUMMA Algorithm"]
        TP25D["_TensorParallel2p5D<br/>Enhanced SUMMA"]
        TP3D["_TensorParallel3D<br/>Cubic Algorithm"]
    end
    
    subgraph "Specialized Layer Types"
        COL["ColLinear1D<br/>Column-wise Linear"]
        ROW["RowLinear1D<br/>Row-wise Linear"]
        LIN2D["Linear2D<br/>2D Matrix Distribution"]
        EMB1D["Embedding1D<br/>Embedding Parallelism"]
        VOCAB["VocabParallelEmbedding1D<br/>Vocabulary Parallelism"]
    end
    
    READY --> TP_FUNC
    TP_FUNC --> TP_INTERNAL
    TP_INTERNAL --> MAPPING
    
    TP_INTERNAL --> TP1D
    TP_INTERNAL --> TP2D
    TP_INTERNAL --> TP25D
    TP_INTERNAL --> TP3D
    
    TP1D --> COL
    TP1D --> ROW
    TP2D --> LIN2D
    TP1D --> EMB1D
    TP1D --> VOCAB
    
    style TP_FUNC fill:#e1f5fe
    style TP_INTERNAL fill:#f3e5f5
```

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:65-89](), [oslo/torch/nn/modules/linear.py:38-161](), [oslo/torch/nn/modules/embedding.py:30-136]()

## Model Architecture Mapping System

OSLO uses a sophisticated mapping system to automatically apply parallelization strategies to different transformer architectures. The mapping system identifies which layers should use which parallelization patterns.

```mermaid
graph LR
    subgraph "Model Classes"
        BERT["BertPreTrainedModel"]
        GPT2["GPT2PreTrainedModel"] 
        T5["T5PreTrainedModel"]
        BART["BartPreTrainedModel"]
    end
    
    subgraph "Mapping Rules"
        COL_MAP["Column()<br/>query, key, value, ffn"]
        ROW_MAP["Row()<br/>attention.dense, ffn_output"]
        OTHER_MAP["Other()<br/>position_embeddings, token_type_embeddings"]
        HEAD_MAP["Head()<br/>lm_head, classifier, qa_outputs"]
        UPDATE_MAP["Update()<br/>num_attention_heads, all_head_size"]
    end
    
    subgraph "Applied Modules"
        COL_LINEAR["ColLinear1D<br/>Parallel Column Operations"]
        ROW_LINEAR["RowLinear1D<br/>Parallel Row Operations"]
        EMBEDDINGS["Embedding1D / VocabParallelEmbedding1D<br/>Distributed Embeddings"]
        CLASSIFIER["Linear2D / Linear3D<br/>Parallel Classification Heads"]
    end
    
    BERT --> COL_MAP
    GPT2 --> COL_MAP
    T5 --> COL_MAP
    BART --> COL_MAP
    
    COL_MAP --> COL_LINEAR
    ROW_MAP --> ROW_LINEAR
    OTHER_MAP --> EMBEDDINGS
    HEAD_MAP --> CLASSIFIER
    
    style COL_MAP fill:#fff3e0
    style ROW_MAP fill:#e8f5e8
    style OTHER_MAP fill:#f3e5f5
    style HEAD_MAP fill:#e1f5fe
```

**Sources:** [oslo/transformers/mapping_utils.py:85-243](), [oslo/torch/nn/parallel/tensor_parallel/tensor_parallel.py:134-214]()

## Parallelization Strategy Comparison

The following table summarizes the key characteristics of each parallelization strategy:

| Strategy | Distribution Target | Communication Pattern | Memory Efficiency | Computation Efficiency |
|----------|-------------------|---------------------|------------------|----------------------|
| **Tensor Parallelism 1D** | Model weights across features | All-reduce, All-gather | High | High |
| **Tensor Parallelism 2D** | Model weights in 2D grid | SUMMA algorithm | Very High | Very High |
| **Tensor Parallelism 2.5D** | Model weights in tesseract | Enhanced SUMMA | Very High | Very High |
| **Tensor Parallelism 3D** | Model weights in 3D cube | Cubic algorithms | Highest | Highest |
| **Pipeline Parallelism** | Model layers across devices | Point-to-point | Medium | Medium |
| **Data Parallelism** | Input batches across devices | All-reduce gradients | Low | High |
| **Expert Parallelism** | Expert modules in MoE | All-to-all routing | High | High |

## Tensor Parallelism Dimensional Scaling

Each tensor parallelism variant requires specific divisibility constraints and offers different scaling characteristics:

```mermaid
graph TD
    subgraph "1D Tensor Parallelism"
        TP1D_IN["in_features % world_size == 0"]
        TP1D_OUT["out_features % world_size == 0"]
        TP1D_SCALE["Linear scaling with devices"]
    end
    
    subgraph "2D Tensor Parallelism" 
        TP2D_IN["in_features % summa_dim == 0"]
        TP2D_OUT["out_features % summa_dim^2 == 0"]
        TP2D_SCALE["Quadratic scaling potential"]
    end
    
    subgraph "2.5D Tensor Parallelism"
        TP25D_IN["in_features % tesseract_dim == 0"]
        TP25D_OUT["out_features % tesseract_dim == 0"]
        TP25D_SCALE["Enhanced 2D with depth"]
    end
    
    subgraph "3D Tensor Parallelism"
        TP3D_IN["in_features % cubic_dim == 0"]
        TP3D_OUT["out_features % cubic_dim^2 == 0"]
        TP3D_SCALE["Cubic scaling potential"]
    end
    
    subgraph "Parallel Context Modes"
        TENSOR_1D["ParallelMode.TENSOR_1D"]
        TENSOR_2D_ROW["ParallelMode.TENSOR_2D_ROW"]
        TENSOR_2D_COL["ParallelMode.TENSOR_2D_COL"]
        TENSOR_2P5D_ROW["ParallelMode.TENSOR_2P5D_ROW"]
        TENSOR_2P5D_COL["ParallelMode.TENSOR_2P5D_COL"]
        TENSOR_2P5D_DEP["ParallelMode.TENSOR_2P5D_DEP"]
        TENSOR_3D_INPUT["ParallelMode.TENSOR_3D_INPUT"]
        TENSOR_3D_WEIGHT["ParallelMode.TENSOR_3D_WEIGHT"]
        TENSOR_3D_OUTPUT["ParallelMode.TENSOR_3D_OUTPUT"]
    end
    
    TP1D_SCALE --> TENSOR_1D
    TP2D_SCALE --> TENSOR_2D_ROW
    TP2D_SCALE --> TENSOR_2D_COL
    TP25D_SCALE --> TENSOR_2P5D_ROW
    TP25D_SCALE --> TENSOR_2P5D_COL
    TP25D_SCALE --> TENSOR_2P5D_DEP
    TP3D_SCALE --> TENSOR_3D_INPUT
    TP3D_SCALE --> TENSOR_3D_WEIGHT
    TP3D_SCALE --> TENSOR_3D_OUTPUT
```

**Sources:** [oslo/torch/nn/modules/linear.py:53-56](), [oslo/torch/nn/modules/linear.py:180-185](), [oslo/torch/nn/modules/linear.py:325-330](), [oslo/torch/nn/modules/linear.py:469-474]()

## Layer Implementation Strategy

OSLO implements parallelization through specialized layer variants that replace standard PyTorch modules. Each parallelization strategy provides optimized implementations for core neural network operations:

```mermaid
graph TB
    subgraph "Standard PyTorch Modules"
        STD_LINEAR["nn.Linear"]
        STD_EMB["nn.Embedding"]
        STD_LN["nn.LayerNorm"]
    end
    
    subgraph "1D Parallel Modules"
        COL1D["ColLinear1D<br/>gather_output=True/False"]
        ROW1D["RowLinear1D<br/>parallel_input=True/False"]
        EMB1D["Embedding1D<br/>gather_output=True"]
        VOCAB1D["VocabParallelEmbedding1D<br/>vocab_range splitting"]
        LN1D["LayerNorm1D<br/>partitioned_dim=normalized_shape"]
    end
    
    subgraph "Multi-Dimensional Modules"
        LIN2D["Linear2D<br/>summa_dim partitioning"]
        LIN25D["Linear2p5D<br/>tesseract_dim partitioning"]
        LIN3D["Linear3D<br/>cubic_dim partitioning"]
        EMB2D["Embedding2D<br/>summa_dim^2 partitioning"]
        LN2D["LayerNorm2D<br/>all_reduce statistics"]
    end
    
    subgraph "Communication Operations"
        GATHER["gather_tensor_1d()"]
        REDUCE["reduce_tensor_1d()"]
        BROADCAST["broadcast_tensor_1d()"]
        SCATTER["scatter_tensor_1d()"]
        MATMUL2D["Matmul_ABT_2D.apply()"]
        MATMUL25D["Matmul_ABT_2p5D.apply()"]
    end
    
    STD_LINEAR --> COL1D
    STD_LINEAR --> ROW1D
    STD_LINEAR --> LIN2D
    
    STD_EMB --> EMB1D
    STD_EMB --> VOCAB1D
    STD_EMB --> EMB2D
    
    STD_LN --> LN1D
    STD_LN --> LN2D
    
    COL1D --> GATHER
    ROW1D --> REDUCE
    ROW1D --> SCATTER
    LIN2D --> MATMUL2D
    LIN25D --> MATMUL25D
    
    style COL1D fill:#fff3e0
    style ROW1D fill:#e8f5e8
    style VOCAB1D fill:#f3e5f5
```

**Sources:** [oslo/torch/nn/modules/linear.py:38-161](), [oslo/torch/nn/modules/embedding.py:30-136](), [oslo/torch/nn/modules/layer_norm.py:73-91](), [oslo/torch/nn/modules/layer_norm.py:93-199]()

## Expert Parallelism Integration

Expert parallelism specifically targets Mixture-of-Experts (MoE) models by distributing expert modules across devices and implementing efficient token routing mechanisms:

```mermaid
graph LR
    subgraph "Model Architecture Support"
        BERT_EP["Bert: ffn → ffn_output"]
        GPT2_EP["GPT2: mlp.c_fc → mlp.c_proj"] 
        T5_EP["T5: DenseReluDense.wi → DenseReluDense.wo"]
        BART_EP["Bart: fc1 → fc2"]
    end
    
    subgraph "Expert Parallel Mapping"
        FRONT["Front()<br/>Expert input layers"]
        BEHIND["Behind()<br/>Expert output layers"]
    end
    
    subgraph "Token Routing System"
        GATE["TopKGate<br/>Token → Expert routing"]
        A2A["AllToAll<br/>Token distribution"]
        EXPERTS["Expert Modules<br/>Distributed computation"]
    end
    
    BERT_EP --> FRONT
    GPT2_EP --> FRONT
    T5_EP --> FRONT
    BART_EP --> FRONT
    
    FRONT --> GATE
    BEHIND --> A2A
    GATE --> EXPERTS
    A2A --> EXPERTS
    
    style FRONT fill:#fff3e0
    style BEHIND fill:#e8f5e8
    style GATE fill:#f3e5f5
```

**Sources:** [oslo/transformers/mapping_utils.py:246-327]()

This parallelization strategy architecture enables OSLO to efficiently scale transformer models across diverse hardware configurations while maintaining compatibility with popular model architectures from Hugging Face Transformers.

---

